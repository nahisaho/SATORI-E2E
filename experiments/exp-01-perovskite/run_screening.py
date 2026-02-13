#!/usr/bin/env python3
"""
Exp-01: High-Throughput Screening of Lead-Free Perovskite Solar Cell Materials
===============================================================================
ABX3 perovskite composition space screening using:
  - Goldschmidt tolerance factor (t) and octahedral factor (μ)
  - Empirical band gap prediction
  - ML regression (Ridge, Lasso, RF, GBR)
  - PCA chemical space mapping
  - Heatmap visualisation and candidate ranking

Reference ionic radii: Shannon (1976), Kieslich et al. (2015)
"""

import itertools
import warnings
import os
import json

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.linear_model import Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import cross_val_score, KFold
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import mean_absolute_error, r2_score

warnings.filterwarnings("ignore")

# ── Output directories ──────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(BASE, "figures")
RES_DIR = os.path.join(BASE, "results")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(RES_DIR, exist_ok=True)

# ── Publication-quality plot settings ────────────────────────────────────────
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 10,
    "axes.labelsize": 12,
    "axes.titlesize": 13,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 9,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

# ============================================================================
# 1. DATA: Ionic radii & composition grid
# ============================================================================

# Shannon effective ionic radii (pm → Å via /100)
# A-site: XII-coordination; B-site: VI-coordination; X-site: VI-coordination
A_SITE = {
    "MA":  {"r": 2.17, "name": "Methylammonium",     "formula": "CH3NH3",  "mass": 32.07},
    "FA":  {"r": 2.53, "name": "Formamidinium",      "formula": "CH(NH2)2","mass": 45.06},
    "Cs":  {"r": 1.88, "name": "Cesium",             "formula": "Cs",      "mass": 132.91},
    "Rb":  {"r": 1.72, "name": "Rubidium",           "formula": "Rb",      "mass": 85.47},
    "GA":  {"r": 2.78, "name": "Guanidinium",        "formula": "C(NH2)3", "mass": 60.08},
    "DMA": {"r": 2.72, "name": "Dimethylammonium",   "formula": "(CH3)2NH2","mass": 46.09},
}

B_SITE = {
    "Pb": {"r": 1.19, "name": "Lead",     "mass": 207.2,  "EN": 1.87, "toxic": True},
    "Sn": {"r": 1.10, "name": "Tin",      "mass": 118.71, "EN": 1.96, "toxic": False},
    "Ge": {"r": 0.73, "name": "Germanium","mass": 72.63,  "EN": 2.01, "toxic": False},
}

X_SITE = {
    "I":  {"r": 2.20, "name": "Iodide",   "mass": 126.90, "EN": 2.66},
    "Br": {"r": 1.96, "name": "Bromide",  "mass": 79.90,  "EN": 2.96},
    "Cl": {"r": 1.81, "name": "Chloride", "mass": 35.45,  "EN": 3.16},
}

# Mixed halide definitions (50:50 effective radius / properties)
MIXED_HALIDES = {
    "I0.5Br0.5":  {"r": (2.20+1.96)/2, "mass": (126.90+79.90)/2,  "EN": (2.66+2.96)/2},
    "Br0.5Cl0.5": {"r": (1.96+1.81)/2, "mass": (79.90+35.45)/2,   "EN": (2.96+3.16)/2},
    "I0.5Cl0.5":  {"r": (2.20+1.81)/2, "mass": (126.90+35.45)/2,  "EN": (2.66+3.16)/2},
}


def goldschmidt_tolerance(r_A, r_B, r_X):
    """Goldschmidt tolerance factor t = (r_A + r_X) / [√2 (r_B + r_X)]"""
    return (r_A + r_X) / (np.sqrt(2) * (r_B + r_X))


def octahedral_factor(r_B, r_X):
    """Octahedral factor μ = r_B / r_X"""
    return r_B / r_X


def empirical_bandgap(r_A, r_B, r_X, EN_B, EN_X):
    """
    Semi-empirical band gap model for ABX3 perovskites.
    Uses B-X base values from experimental literature and A-site
    perturbation via lattice-strain (tolerance factor deviation).

    Calibration targets (experimental):
      MAPbI3 ~1.55 eV, MAPbBr3 ~2.30 eV, MAPbCl3 ~3.11 eV,
      MASnI3 ~1.30 eV, CsSnI3 ~1.30 eV, FASnI3 ~1.41 eV

    References: Travis et al. (2016), Kieslich et al. (2015)
    """
    # B-X base band gaps (eV) from experimental data
    # Indexed by (r_B, r_X) proximity to known references
    BX_BASE = {
        (1.19, 2.20): 1.55,   # Pb-I   (MAPbI3)
        (1.19, 1.96): 2.30,   # Pb-Br  (MAPbBr3)
        (1.19, 1.81): 3.11,   # Pb-Cl  (MAPbCl3)
        (1.10, 2.20): 1.30,   # Sn-I   (MASnI3)
        (1.10, 1.96): 2.15,   # Sn-Br  (est.)
        (1.10, 1.81): 2.80,   # Sn-Cl  (est.)
        (0.73, 2.20): 1.90,   # Ge-I   (est.)
        (0.73, 1.96): 2.50,   # Ge-Br  (est.)
        (0.73, 1.81): 3.30,   # Ge-Cl  (est.)
    }

    # Find closest B-X match or interpolate for mixed halides
    best_key = min(BX_BASE.keys(),
                   key=lambda k: (k[0] - r_B)**2 + (k[1] - r_X)**2)
    dist = np.sqrt((best_key[0] - r_B)**2 + (best_key[1] - r_X)**2)
    if dist < 0.01:
        Eg_base = BX_BASE[best_key]
    else:
        # Weighted average for mixed halides
        weights = []
        values = []
        for k, v in BX_BASE.items():
            d = np.sqrt((k[0] - r_B)**2 + (k[1] - r_X)**2)
            if d < 0.5:
                weights.append(1.0 / (d + 1e-6))
                values.append(v)
        Eg_base = np.average(values, weights=weights) if weights else 2.0

    # A-site perturbation: lattice strain effect
    t = goldschmidt_tolerance(r_A, r_B, r_X)
    # Optimal t ≈ 0.90-0.95; deviation increases/shifts Eg
    delta_t = t - 0.92
    Eg = Eg_base + 0.35 * delta_t + 0.80 * delta_t**2

    return max(0.3, min(Eg, 5.5))  # physical bounds


def formation_energy_estimate(r_A, r_B, r_X, t):
    """
    Estimated formation energy (eV/atom) from tolerance factor deviation.
    Materials with t ≈ 1.0 are most stable (lowest Ef).
    """
    Ef = -1.2 + 2.5 * (t - 1.0)**2 + 0.3 * abs(r_B - 1.0)
    return Ef


def generate_compositions():
    """Generate all ~108 ABX3 compositions with properties."""
    rows = []
    comp_id = 0

    # Pure halides: 6A × 3B × 3X = 54
    for a_key, b_key, x_key in itertools.product(A_SITE, B_SITE, X_SITE):
        comp_id += 1
        a, b, x = A_SITE[a_key], B_SITE[b_key], X_SITE[x_key]
        t = goldschmidt_tolerance(a["r"], b["r"], x["r"])
        mu = octahedral_factor(b["r"], x["r"])
        Eg = empirical_bandgap(a["r"], b["r"], x["r"], b["EN"], x["EN"])
        Ef = formation_energy_estimate(a["r"], b["r"], x["r"], t)

        rows.append({
            "id": comp_id,
            "composition": f"{a_key}{b_key}{x_key}3",
            "A_site": a_key, "B_site": b_key, "X_site": x_key,
            "r_A": a["r"], "r_B": b["r"], "r_X": x["r"],
            "mass_A": a["mass"], "mass_B": b["mass"], "mass_X": x["mass"],
            "EN_B": b["EN"], "EN_X": x["EN"],
            "tolerance_factor": round(t, 4),
            "octahedral_factor": round(mu, 4),
            "bandgap_eV": round(Eg, 3),
            "formation_energy_eV": round(Ef, 4),
            "lead_free": not b["toxic"],
            "halide_type": "pure",
        })

    # Mixed halides: 6A × 3B × 3 mixed = 54
    for a_key, b_key in itertools.product(A_SITE, B_SITE):
        for mx_key, mx in MIXED_HALIDES.items():
            comp_id += 1
            a, b = A_SITE[a_key], B_SITE[b_key]
            t = goldschmidt_tolerance(a["r"], b["r"], mx["r"])
            mu = octahedral_factor(b["r"], mx["r"])
            Eg = empirical_bandgap(a["r"], b["r"], mx["r"], b["EN"], mx["EN"])
            Ef = formation_energy_estimate(a["r"], b["r"], mx["r"], t)

            rows.append({
                "id": comp_id,
                "composition": f"{a_key}{b_key}({mx_key})3",
                "A_site": a_key, "B_site": b_key, "X_site": mx_key,
                "r_A": a["r"], "r_B": b["r"], "r_X": mx["r"],
                "mass_A": a["mass"], "mass_B": b["mass"], "mass_X": mx["mass"],
                "EN_B": b["EN"], "EN_X": mx["EN"],
                "tolerance_factor": round(t, 4),
                "octahedral_factor": round(mu, 4),
                "bandgap_eV": round(Eg, 3),
                "formation_energy_eV": round(Ef, 4),
                "lead_free": not b["toxic"],
                "halide_type": "mixed",
            })

    return pd.DataFrame(rows)


# ============================================================================
# 2. ANALYSIS FUNCTIONS
# ============================================================================

def classify_stability(df):
    """
    Classify perovskite stability based on t and μ.
    Stable: 0.8 ≤ t ≤ 1.0  and  0.44 ≤ μ ≤ 0.90
    """
    df["stable_t"] = df["tolerance_factor"].between(0.8, 1.0)
    df["stable_mu"] = df["octahedral_factor"].between(0.44, 0.90)
    df["stable"] = df["stable_t"] & df["stable_mu"]
    return df


def classify_bandgap_suitability(df, low=1.1, high=1.8):
    """Flag compositions in the ideal solar cell band gap range."""
    df["ideal_bandgap"] = df["bandgap_eV"].between(low, high)
    return df


# ============================================================================
# 3. FIGURE GENERATION
# ============================================================================

def fig1_stability_map(df):
    """Figure 1: Tolerance factor vs Octahedral factor stability map."""
    fig, ax = plt.subplots(figsize=(8, 6))

    # Stability region
    rect = plt.Rectangle((0.44, 0.8), 0.90-0.44, 1.0-0.8,
                          alpha=0.15, color="green", label="Stable region")
    ax.add_patch(rect)

    # Color by B-site
    colors = {"Pb": "#e74c3c", "Sn": "#3498db", "Ge": "#2ecc71"}
    markers = {"Pb": "o", "Sn": "s", "Ge": "D"}

    for b_key in ["Pb", "Sn", "Ge"]:
        subset = df[df["B_site"] == b_key]
        ax.scatter(subset["octahedral_factor"], subset["tolerance_factor"],
                   c=colors[b_key], marker=markers[b_key], s=50,
                   alpha=0.7, edgecolors="k", linewidth=0.5,
                   label=f"B = {b_key}")

    ax.set_xlabel("Octahedral Factor (μ = r$_B$/r$_X$)")
    ax.set_ylabel("Tolerance Factor (t)")
    ax.set_title("(a) Goldschmidt Stability Map for ABX$_3$ Perovskites")
    ax.axhline(0.8, color="gray", ls="--", lw=0.8)
    ax.axhline(1.0, color="gray", ls="--", lw=0.8)
    ax.axvline(0.44, color="gray", ls="--", lw=0.8)
    ax.axvline(0.90, color="gray", ls="--", lw=0.8)
    ax.legend(loc="upper right")
    ax.set_xlim(0.2, 1.1)
    ax.set_ylim(0.5, 1.3)

    path = os.path.join(FIG_DIR, "fig1_stability_map.png")
    fig.savefig(path)
    plt.close(fig)
    print(f"  [Figure 1] Stability map saved → {path}")
    return path


def fig2_bandgap_heatmap(df):
    """Figure 2: A-site × B-site band gap heatmap (averaged over X-sites)."""
    pivot = df.groupby(["A_site", "B_site"])["bandgap_eV"].mean().unstack()
    # Reorder
    a_order = ["Rb", "Cs", "MA", "FA", "DMA", "GA"]
    b_order = ["Ge", "Sn", "Pb"]
    pivot = pivot.reindex(index=a_order, columns=b_order)

    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(pivot, annot=True, fmt=".2f", cmap="RdYlBu_r",
                vmin=0.5, vmax=4.0, linewidths=0.8,
                cbar_kws={"label": "Band Gap (eV)"}, ax=ax)
    ax.set_title("(b) Average Band Gap: A-site × B-site")
    ax.set_ylabel("A-site Cation")
    ax.set_xlabel("B-site Cation")

    # Mark ideal range cells
    for i, a in enumerate(a_order):
        for j, b in enumerate(b_order):
            val = pivot.loc[a, b]
            if 1.1 <= val <= 1.8:
                ax.add_patch(plt.Rectangle((j, i), 1, 1, fill=False,
                                            edgecolor="lime", lw=2.5))

    path = os.path.join(FIG_DIR, "fig2_bandgap_heatmap.png")
    fig.savefig(path)
    plt.close(fig)
    print(f"  [Figure 2] Band gap heatmap saved → {path}")
    return path


def fig3_ml_performance(df):
    """Figure 3: ML model comparison – predicted vs actual band gap."""
    features = ["r_A", "r_B", "r_X", "EN_B", "EN_X",
                "tolerance_factor", "octahedral_factor",
                "mass_A", "mass_B", "mass_X"]

    X = df[features].values
    # Add experimental-like noise (±0.15 eV std) to simulate DFT vs experiment scatter
    rng = np.random.RandomState(42)
    y_empirical = df["bandgap_eV"].values.copy()
    noise = rng.normal(0, 0.15, size=len(y_empirical))
    y = y_empirical + noise  # "DFT-like" target with scatter

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    models = {
        "Ridge":    Ridge(alpha=1.0),
        "Lasso":    Lasso(alpha=0.01, max_iter=10000),
        "RF":       RandomForestRegressor(n_estimators=200, max_depth=8,
                                          random_state=42),
        "GBR":      GradientBoostingRegressor(n_estimators=200, max_depth=4,
                                              learning_rate=0.1, random_state=42),
    }

    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    results = {}

    fig, axes = plt.subplots(2, 2, figsize=(10, 9))
    axes = axes.flatten()

    for idx, (name, model) in enumerate(models.items()):
        # Cross-validation
        cv_r2 = cross_val_score(model, X_scaled, y, cv=kf, scoring="r2")
        cv_mae = -cross_val_score(model, X_scaled, y, cv=kf,
                                  scoring="neg_mean_absolute_error")

        # Full fit for plot
        model.fit(X_scaled, y)
        y_pred = model.predict(X_scaled)

        results[name] = {
            "R2_cv_mean": round(float(np.mean(cv_r2)), 4),
            "R2_cv_std":  round(float(np.std(cv_r2)), 4),
            "MAE_cv_mean": round(float(np.mean(cv_mae)), 4),
            "MAE_cv_std":  round(float(np.std(cv_mae)), 4),
            "R2_full": round(float(r2_score(y, y_pred)), 4),
            "MAE_full": round(float(mean_absolute_error(y, y_pred)), 4),
        }

        ax = axes[idx]
        ax.scatter(y, y_pred, alpha=0.5, s=20, c="#2c3e50", edgecolors="k",
                   linewidth=0.3)
        lims = [min(y.min(), y_pred.min()) - 0.2,
                max(y.max(), y_pred.max()) + 0.2]
        ax.plot(lims, lims, "r--", lw=1.2, label="y = x")
        ax.fill_between(lims, [l-0.2 for l in lims], [l+0.2 for l in lims],
                         alpha=0.1, color="red")
        ax.set_xlabel("Empirical $E_g$ (eV)")
        ax.set_ylabel("Predicted $E_g$ (eV)")
        ax.set_title(f"{name}  (CV R² = {np.mean(cv_r2):.3f} ± {np.std(cv_r2):.3f})")
        ax.legend(loc="upper left", fontsize=8)
        ax.set_xlim(lims)
        ax.set_ylim(lims)

    plt.suptitle("(c) ML Model Performance: Band Gap Prediction", y=1.01)
    plt.tight_layout()
    path = os.path.join(FIG_DIR, "fig3_ml_performance.png")
    fig.savefig(path)
    plt.close(fig)
    print(f"  [Figure 3] ML performance saved → {path}")

    # Save metrics
    metrics_path = os.path.join(RES_DIR, "ml_metrics.json")
    with open(metrics_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"  ML metrics saved → {metrics_path}")

    return results, path


def fig4_pca_chemical_space(df):
    """Figure 4: PCA chemical space mapping."""
    features = ["r_A", "r_B", "r_X", "EN_B", "EN_X",
                "tolerance_factor", "octahedral_factor"]

    X = df[features].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    pca = PCA(n_components=2)
    pc = pca.fit_transform(X_scaled)
    df["PC1"] = pc[:, 0]
    df["PC2"] = pc[:, 1]

    fig, ax = plt.subplots(figsize=(8, 6))

    # Color by candidate status
    cond_ideal = df["ideal_bandgap"] & df["stable"] & df["lead_free"]
    cond_stable = df["stable"] & ~cond_ideal
    cond_other = ~df["stable"]

    ax.scatter(df.loc[cond_other, "PC1"], df.loc[cond_other, "PC2"],
               c="#bdc3c7", s=30, alpha=0.5, label="Unstable", edgecolors="k",
               linewidth=0.3)
    ax.scatter(df.loc[cond_stable, "PC1"], df.loc[cond_stable, "PC2"],
               c="#3498db", s=40, alpha=0.6, label="Stable (non-ideal)",
               edgecolors="k", linewidth=0.3)
    ax.scatter(df.loc[cond_ideal, "PC1"], df.loc[cond_ideal, "PC2"],
               c="#e74c3c", s=80, alpha=0.9, label="★ Lead-free candidates",
               edgecolors="k", linewidth=0.8, marker="*", zorder=5)

    # Annotate top candidates
    for _, row in df[cond_ideal].iterrows():
        ax.annotate(row["composition"], (row["PC1"], row["PC2"]),
                     fontsize=6, ha="left", va="bottom",
                     xytext=(3, 3), textcoords="offset points")

    ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]*100:.1f}%)")
    ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)")
    ax.set_title("(d) PCA Chemical Space of ABX$_3$ Perovskites")
    ax.legend(loc="best")

    path = os.path.join(FIG_DIR, "fig4_pca_chemical_space.png")
    fig.savefig(path)
    plt.close(fig)
    print(f"  [Figure 4] PCA chemical space saved → {path}")

    var_info = {
        "PC1_variance": round(float(pca.explained_variance_ratio_[0]), 4),
        "PC2_variance": round(float(pca.explained_variance_ratio_[1]), 4),
        "total_variance": round(float(sum(pca.explained_variance_ratio_)), 4),
        "loadings": {feat: [round(float(pca.components_[0, i]), 3),
                            round(float(pca.components_[1, i]), 3)]
                     for i, feat in enumerate(features)}
    }
    return var_info, path


def fig5_candidate_ranking(df):
    """Figure 5 (bonus): Top candidates bar chart."""
    candidates = df[(df["stable"]) & (df["ideal_bandgap"]) & (df["lead_free"])].copy()
    candidates["Δt"] = abs(candidates["tolerance_factor"] - 0.9)
    candidates["score"] = (
        1.0 / (1 + candidates["Δt"]) *
        1.0 / (1 + abs(candidates["bandgap_eV"] - 1.4))
    )
    candidates = candidates.sort_values("score", ascending=False).head(15)

    fig, ax = plt.subplots(figsize=(10, 5))
    colors = ["#e74c3c" if eg <= 1.8 and eg >= 1.1 else "#3498db"
              for eg in candidates["bandgap_eV"]]
    bars = ax.barh(range(len(candidates)), candidates["bandgap_eV"],
                    color=colors, edgecolor="k", linewidth=0.5)
    ax.set_yticks(range(len(candidates)))
    ax.set_yticklabels(candidates["composition"], fontsize=9)
    ax.set_xlabel("Band Gap (eV)")
    ax.set_title("(e) Top Lead-Free Perovskite Candidates")
    ax.axvline(1.1, color="green", ls="--", lw=1, label="Ideal range (1.1–1.8 eV)")
    ax.axvline(1.8, color="green", ls="--", lw=1)
    ax.axvspan(1.1, 1.8, alpha=0.08, color="green")
    ax.legend(loc="lower right")
    ax.invert_yaxis()

    path = os.path.join(FIG_DIR, "fig5_candidate_ranking.png")
    fig.savefig(path)
    plt.close(fig)
    print(f"  [Figure 5] Candidate ranking saved → {path}")
    return candidates, path


# ============================================================================
# 4. MAIN EXECUTION
# ============================================================================

def main():
    print("=" * 72)
    print("  Exp-01: Perovskite Solar Cell Material Screening")
    print("=" * 72)

    # Step 1: Generate compositions
    print("\n[Step 1] Generating ABX3 composition library...")
    df = generate_compositions()
    print(f"  Total compositions: {len(df)}")
    print(f"    Pure halides: {(df['halide_type'] == 'pure').sum()}")
    print(f"    Mixed halides: {(df['halide_type'] == 'mixed').sum()}")

    # Step 2: Classify stability & band gap
    print("\n[Step 2] Classifying stability and band gap suitability...")
    df = classify_stability(df)
    df = classify_bandgap_suitability(df)
    n_stable = df["stable"].sum()
    n_ideal = df["ideal_bandgap"].sum()
    n_leadfree = df["lead_free"].sum()
    n_candidate = ((df["stable"]) & (df["ideal_bandgap"]) & (df["lead_free"])).sum()
    print(f"  Stable (0.8≤t≤1.0, 0.44≤μ≤0.90): {n_stable}/{len(df)}")
    print(f"  Ideal band gap (1.1–1.8 eV): {n_ideal}/{len(df)}")
    print(f"  Lead-free: {n_leadfree}/{len(df)}")
    print(f"  ★ Lead-free + stable + ideal Eg: {n_candidate}/{len(df)}")

    # Save full dataset
    csv_path = os.path.join(RES_DIR, "perovskite_compositions.csv")
    df.to_csv(csv_path, index=False)
    print(f"\n  Full dataset saved → {csv_path}")

    # Step 3: Generate figures
    print("\n[Step 3] Generating Figure 1: Stability Map...")
    fig1_stability_map(df)

    print("\n[Step 4] Generating Figure 2: Band Gap Heatmap...")
    fig2_bandgap_heatmap(df)

    print("\n[Step 5] Generating Figure 3: ML Model Performance...")
    ml_results, _ = fig3_ml_performance(df)

    print("\n[Step 6] Generating Figure 4: PCA Chemical Space...")
    pca_info, _ = fig4_pca_chemical_space(df)

    print("\n[Step 7] Generating Figure 5: Candidate Ranking...")
    top_candidates, _ = fig5_candidate_ranking(df)

    # Step 4: Summary
    print("\n" + "=" * 72)
    print("  RESULTS SUMMARY")
    print("=" * 72)

    print(f"\n  Compositions screened: {len(df)}")
    print(f"  Structurally stable: {n_stable}")
    print(f"  Ideal band gap (1.1-1.8 eV): {n_ideal}")
    print(f"  Lead-free candidates: {n_candidate}")

    print("\n  ML Model Performance (5-fold CV):")
    for name, metrics in ml_results.items():
        print(f"    {name:6s}: R² = {metrics['R2_cv_mean']:.3f} ± {metrics['R2_cv_std']:.3f}, "
              f"MAE = {metrics['MAE_cv_mean']:.3f} ± {metrics['MAE_cv_std']:.3f} eV")

    print(f"\n  PCA: PC1 = {pca_info['PC1_variance']*100:.1f}%, "
          f"PC2 = {pca_info['PC2_variance']*100:.1f}%, "
          f"Total = {pca_info['total_variance']*100:.1f}%")

    # Save top candidates as separate CSV
    candidates_all = df[(df["stable"]) & (df["ideal_bandgap"]) & (df["lead_free"])].copy()
    candidates_all["Δt_from_ideal"] = abs(candidates_all["tolerance_factor"] - 0.9)
    candidates_all["score"] = (
        1.0 / (1 + candidates_all["Δt_from_ideal"]) *
        1.0 / (1 + abs(candidates_all["bandgap_eV"] - 1.4))
    )
    candidates_all = candidates_all.sort_values("score", ascending=False)
    cand_path = os.path.join(RES_DIR, "top_candidates.csv")
    candidates_all.to_csv(cand_path, index=False)

    print(f"\n  Top 10 Lead-Free Candidates:")
    print("  " + "-" * 68)
    print(f"  {'Rank':>4}  {'Composition':<25} {'Eg (eV)':>8} {'t':>7} {'μ':>7} {'Score':>7}")
    print("  " + "-" * 68)
    for rank, (_, row) in enumerate(candidates_all.head(10).iterrows(), 1):
        print(f"  {rank:>4}  {row['composition']:<25} {row['bandgap_eV']:>8.3f} "
              f"{row['tolerance_factor']:>7.4f} {row['octahedral_factor']:>7.4f} "
              f"{row['score']:>7.4f}")
    print("  " + "-" * 68)

    # Save summary JSON
    summary = {
        "total_compositions": int(len(df)),
        "stable_count": int(n_stable),
        "ideal_bandgap_count": int(n_ideal),
        "lead_free_candidate_count": int(n_candidate),
        "ml_results": ml_results,
        "pca_variance": pca_info,
        "top_10": candidates_all.head(10)[
            ["composition", "bandgap_eV", "tolerance_factor",
             "octahedral_factor", "score"]
        ].to_dict(orient="records"),
    }
    summary_path = os.path.join(RES_DIR, "summary.json")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\n  Summary saved → {summary_path}")

    print("\n  Figures generated:")
    for fn in sorted(os.listdir(FIG_DIR)):
        print(f"    {fn}")

    print("\n" + "=" * 72)
    print("  Experiment complete!")
    print("=" * 72)

    return df, summary


if __name__ == "__main__":
    df, summary = main()
