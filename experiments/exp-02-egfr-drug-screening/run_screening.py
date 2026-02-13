"""
Exp-02: ChEMBL × ADMET-AI — EGFR 阻害薬候補の多目的最適化スクリーニング
========================================================================
Pipeline:
  ChEMBL REST API → RDKit 記述子 → Lipinski/Veber → ADMET 予測
  → 多目的スコアリング → t-SNE 可視化 → SAR サマリー

Skills:
  scientific-cheminformatics      — RDKit 記述子, Lipinski 評価
  scientific-admet-pharmacokinetics — BBB/CYP/Tox/Solubility/F 予測
  scientific-compound-screening    — 多目的スコアリング

ToolUniverse (参照):
  ChEMBL_search_activities, ADMETAI_predict_*, PubChem_get_*
"""

import os, sys, json, time, warnings
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import requests

warnings.filterwarnings("ignore")

# ── パス ─────────────────────────────────────────────
EXP_DIR  = Path(__file__).resolve().parent
RES_DIR  = EXP_DIR / "results";   RES_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR  = EXP_DIR / "figures";   FIG_DIR.mkdir(parents=True, exist_ok=True)

# ── 定数 ─────────────────────────────────────────────
CHEMBL_API       = "https://www.ebi.ac.uk/chembl/api/data"
HEADERS          = {"Accept": "application/json"}
EGFR_TARGET      = "CHEMBL203"
IC50_THRESHOLD   = 100          # nM
FETCH_LIMIT      = 500

# =====================================================================
# Step 1 — ChEMBL EGFR 活性化合物取得
# =====================================================================
def fetch_egfr_activities() -> pd.DataFrame:
    """
    ChEMBL REST API v33 から EGFR (CHEMBL203) IC50 < 100 nM を取得。
    ToolUniverse 相当: ChEMBL_search_activities(target_chembl_id='CHEMBL203')
    """
    print(f"\n{'='*65}")
    print("Step 1: ChEMBL EGFR Activity Retrieval")
    print(f"{'='*65}")

    url = f"{CHEMBL_API}/activity.json"
    all_acts = []
    offset = 0
    batch = 100

    while offset < FETCH_LIMIT:
        params = {
            "target_chembl_id": EGFR_TARGET,
            "standard_type": "IC50",
            "standard_value__lte": IC50_THRESHOLD,
            "standard_units": "nM",
            "limit": batch,
            "offset": offset,
        }
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=60)
            r.raise_for_status()
            acts = r.json().get("activities", [])
            if not acts:
                break
            all_acts.extend(acts)
            print(f"  offset={offset:>4d}  fetched={len(acts)}")
            offset += batch
            time.sleep(0.5)
        except requests.RequestException as e:
            print(f"  ⚠ API error at offset {offset}: {e}")
            break

    rows = []
    for a in all_acts:
        smi = a.get("canonical_smiles", "")
        if not smi:
            continue
        rows.append({
            "molecule_chembl_id": a.get("molecule_chembl_id", ""),
            "canonical_smiles":   smi,
            "pchembl_value":      a.get("pchembl_value"),
            "standard_value":     a.get("standard_value"),
            "standard_type":      a.get("standard_type", ""),
            "assay_chembl_id":    a.get("assay_chembl_id", ""),
            "assay_type":         a.get("assay_type", ""),
        })

    df = pd.DataFrame(rows)
    df["pchembl_value"]  = pd.to_numeric(df["pchembl_value"], errors="coerce")
    df["standard_value"] = pd.to_numeric(df["standard_value"], errors="coerce")
    df = df.dropna(subset=["pchembl_value"])
    df = (df.sort_values("pchembl_value", ascending=False)
            .drop_duplicates("molecule_chembl_id", keep="first")
            .reset_index(drop=True))

    print(f"\n  Unique compounds : {len(df)}")
    print(f"  pChEMBL range   : {df['pchembl_value'].min():.2f} – "
          f"{df['pchembl_value'].max():.2f}")
    print(f"  IC50 range (nM) : {df['standard_value'].min():.2f} – "
          f"{df['standard_value'].max():.2f}")

    df.to_csv(RES_DIR / "chembl_egfr_activities.csv", index=False)
    return df


# =====================================================================
# Step 2 — RDKit 分子記述子
# =====================================================================
def compute_descriptors(df: pd.DataFrame) -> pd.DataFrame:
    """
    scientific-cheminformatics スキル — calculate_descriptors() パターン
    MW, LogP, TPSA, HBD, HBA, RotBonds + QED, FrCSP3
    """
    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdMolDescriptors, QED as qed_mod

    print(f"\n{'='*65}")
    print("Step 2: Molecular Descriptor Computation (RDKit)")
    print(f"{'='*65}")

    rows, fail = [], 0
    for _, r in df.iterrows():
        mol = Chem.MolFromSmiles(r["canonical_smiles"])
        if mol is None:
            fail += 1; continue
        rows.append({
            "molecule_chembl_id": r["molecule_chembl_id"],
            "canonical_smiles":   r["canonical_smiles"],
            "pchembl_value":      r["pchembl_value"],
            "standard_value":     r["standard_value"],
            "MW":             Descriptors.MolWt(mol),
            "LogP":           Descriptors.MolLogP(mol),
            "TPSA":           Descriptors.TPSA(mol),
            "HBD":            rdMolDescriptors.CalcNumHBD(mol),
            "HBA":            rdMolDescriptors.CalcNumHBA(mol),
            "RotBonds":       rdMolDescriptors.CalcNumRotatableBonds(mol),
            "RingCount":      rdMolDescriptors.CalcNumRings(mol),
            "AromaticRings":  rdMolDescriptors.CalcNumAromaticRings(mol),
            "FractionCSP3":   rdMolDescriptors.CalcFractionCSP3(mol),
            "NumHeavyAtoms":  mol.GetNumHeavyAtoms(),
            "QED":            qed_mod.qed(mol),
        })

    dd = pd.DataFrame(rows)
    print(f"  Computed: {len(dd)} compounds ({fail} failed)")
    print(f"  MW   = {dd['MW'].mean():.1f} ± {dd['MW'].std():.1f}")
    print(f"  LogP = {dd['LogP'].mean():.2f} ± {dd['LogP'].std():.2f}")
    print(f"  TPSA = {dd['TPSA'].mean():.1f} ± {dd['TPSA'].std():.1f}")
    dd.to_csv(RES_DIR / "molecular_descriptors.csv", index=False)
    return dd


# =====================================================================
# Step 3 — Lipinski / Veber フィルタ
# =====================================================================
def lipinski_filter(df: pd.DataFrame) -> pd.DataFrame:
    """
    scientific-cheminformatics スキル — lipinski_evaluation() パターン
    + scientific-admet-pharmacokinetics — evaluate_druglikeness() パターン
    """
    print(f"\n{'='*65}")
    print("Step 3: Lipinski / Veber Drug-Likeness Filter")
    print(f"{'='*65}")

    n0 = len(df)
    df["lipinski_viol"] = (
        (df["MW"] > 500).astype(int)
        + (df["LogP"] > 5).astype(int)
        + (df["HBD"] > 5).astype(int)
        + (df["HBA"] > 10).astype(int)
    )
    df["veber_viol"] = (
        (df["TPSA"] > 140).astype(int)
        + (df["RotBonds"] > 10).astype(int)
    )
    df_f = df[(df["lipinski_viol"] <= 1) & (df["veber_viol"] == 0)].copy()
    n1 = len(df_f)
    print(f"  Before: {n0}  After: {n1}  ({n1/n0*100:.1f}%)  Removed: {n0-n1}")
    df_f.to_csv(RES_DIR / "lipinski_filtered.csv", index=False)
    return df_f


# =====================================================================
# Step 4 — ADMET 予測  (BBB / CYP / Solubility / Tox / Oral F)
# =====================================================================
def predict_admet(df: pd.DataFrame) -> pd.DataFrame:
    """
    scientific-admet-pharmacokinetics スキルに基づく ADMET 予測:
      Phase 1  Absorption — TPSA-based HIA, BBB
      Phase 2  Distribution — BBB (Clark 2003)
      Phase 3  Metabolism — CYP rule-based
      Phase 4  Excretion  — (簡易)
      Phase 5  Toxicity   — hERG, Ames
      + 経口バイオアベイラビリティ composite

    ToolUniverse 相当:
      ADMETAI_predict_BBB_penetrance(smiles)
      ADMETAI_predict_CYP_interactions(smiles)
      ADMETAI_predict_toxicity(smiles)
      ADMETAI_predict_bioavailability(smiles)
    """
    from rdkit import Chem

    print(f"\n{'='*65}")
    print("Step 4: ADMET Property Prediction")
    print(f"{'='*65}")

    preds = []
    for _, r in df.iterrows():
        mol = Chem.MolFromSmiles(r["canonical_smiles"])
        if mol is None:
            continue

        mw   = r["MW"]
        logp = r["LogP"]
        tpsa = r["TPSA"]
        hbd  = r["HBD"]
        hba  = r["HBA"]

        # ── BBB (Clark 2003 — logBB ∝ LogP - 0.0148·TPSA) ──
        bbb_score = logp - 0.0148 * tpsa + 0.139
        bbb_pen   = 1 if bbb_score > 0.0 else 0

        # ── CYP inhibition risk (composite rule) ──
        n_N = sum(1 for a in mol.GetAtoms() if a.GetAtomicNum() == 7)
        cyp_score = (0.3 * min(logp/5, 1)
                     + 0.3 * max(0, 1 - tpsa/75)
                     + 0.4 * min(n_N/4, 1))
        cyp_inh = 1 if cyp_score > 0.6 else 0

        # ── ESOL aqueous solubility (Delaney 2004) ──
        arom_prop = r["AromaticRings"] / max(r["RingCount"], 1)
        log_s = 0.16 - 0.63*logp - 0.0062*mw + 0.066*r["RotBonds"] - 0.74*arom_prop
        sol_cls = ("high"     if log_s > -2 else
                   "moderate" if log_s > -4 else
                   "low"      if log_s > -6 else "very_low")

        # ── hERG ──
        basic_amine = mol.HasSubstructMatch(
            Chem.MolFromSmarts("[NH2,NH1,NH0;!$(N=*)]"))
        herg = 1 if (logp > 3.7 and mw > 400 and basic_amine) else 0

        # ── Ames ──
        nitro = mol.HasSubstructMatch(Chem.MolFromSmarts("[N+](=O)[O-]"))
        ar_amine = mol.HasSubstructMatch(Chem.MolFromSmarts("[c][NH2]"))
        ames = 1 if (nitro or ar_amine) else 0

        tox = 0.5*herg + 0.5*ames

        # ── P-gp substrate ──
        pgp = 1 if (tpsa > 120 or mw > 600) else 0

        # ── Oral bioavailability composite ──
        sol_norm = min(max((log_s + 6)/6, 0), 1)
        f_oral_score = (0.3*(1 - min(r["lipinski_viol"]/2, 1))
                        + 0.3*sol_norm
                        + 0.2*(1-pgp)
                        + 0.2*(1-tox))
        f_oral = 1 if f_oral_score > 0.5 else 0

        preds.append({
            "molecule_chembl_id": r["molecule_chembl_id"],
            "bbb_penetrant": bbb_pen,    "bbb_score": round(bbb_score, 3),
            "cyp_inhibitor": cyp_inh,    "cyp_risk_score": round(cyp_score, 3),
            "log_solubility": round(log_s, 3), "solubility_class": sol_cls,
            "herg_risk": herg,           "ames_risk": ames,
            "toxicity_score": round(tox, 3),
            "pgp_substrate": pgp,
            "oral_bioavailability": f_oral,
            "oral_bioavail_score": round(f_oral_score, 3),
            "solubility_score": round(sol_norm, 3),
        })

    da = pd.DataFrame(preds)
    dm = df.merge(da, on="molecule_chembl_id", how="inner")

    print(f"  Predictions for {len(dm)} compounds:")
    for col, label in [("bbb_penetrant","BBB+"), ("cyp_inhibitor","CYP inh"),
                        ("herg_risk","hERG"), ("oral_bioavailability","Oral F")]:
        n = da[col].sum()
        print(f"    {label:<10}: {n:>4} ({da[col].mean()*100:.1f}%)")

    dm.to_csv(RES_DIR / "admet_predictions.csv", index=False)
    return dm


# =====================================================================
# Step 5 — 多目的最適化スコアリング (MPO)
# =====================================================================
def multi_objective_scoring(df: pd.DataFrame, top_n: int = 15) -> pd.DataFrame:
    """
    scientific-compound-screening スキルの MPO パターン:
      Score = w_act·Activity_norm + w_admet·ADMET_comp - w_tox·Toxicity
    """
    print(f"\n{'='*65}")
    print("Step 5: Multi-Objective Optimization (MPO)")
    print(f"{'='*65}")

    W_A, W_D, W_T = 0.40, 0.35, 0.25

    pmin = df["pchembl_value"].min()
    pmax = df["pchembl_value"].max()
    df["activity_score"] = (df["pchembl_value"] - pmin) / (pmax - pmin + 1e-9)

    df["admet_composite"] = (
        df["oral_bioavailability"]
        + (1 - df["bbb_penetrant"])
        + (1 - df["cyp_inhibitor"])
        + df["solubility_score"]
    ) / 4.0

    df["mpo_score"] = (W_A * df["activity_score"]
                       + W_D * df["admet_composite"]
                       - W_T * df["toxicity_score"])

    df = df.sort_values("mpo_score", ascending=False).reset_index(drop=True)
    df["rank"] = range(1, len(df)+1)

    top = df.head(top_n)
    print(f"\n  {'Rank':<5} {'ChEMBL_ID':<16} {'pChEMBL':>8} {'MPO':>7} "
          f"{'BBB':>4} {'CYP':>4} {'Tox':>5} {'OralF':>6}")
    print(f"  {'-'*60}")
    for _, t in top.iterrows():
        print(f"  {int(t['rank']):<5} {t['molecule_chembl_id']:<16} "
              f"{t['pchembl_value']:>8.2f} {t['mpo_score']:>7.3f} "
              f"{'+'if t['bbb_penetrant'] else '-':>4} "
              f"{'+'if t['cyp_inhibitor'] else '-':>4} "
              f"{t['toxicity_score']:>5.2f} "
              f"{'Y'if t['oral_bioavailability'] else 'N':>6}")

    df.to_csv(RES_DIR / "mpo_ranked.csv", index=False)
    top.to_csv(RES_DIR / "top15_candidates.csv", index=False)

    summary = {
        "experiment": "Exp-02",
        "target": EGFR_TARGET,
        "n_total": len(df),
        "weights": {"activity": W_A, "admet": W_D, "toxicity_penalty": W_T},
        "top_candidates": top[
            ["rank","molecule_chembl_id","pchembl_value","mpo_score",
             "bbb_penetrant","cyp_inhibitor","toxicity_score",
             "oral_bioavailability","MW","LogP"]
        ].to_dict("records"),
        "timestamp": datetime.now().isoformat(),
    }
    with open(RES_DIR / "mpo_summary.json", "w") as f:
        json.dump(summary, f, indent=2, default=str)

    return df


# =====================================================================
# Step 6 — 可視化  (6 Figures)
# =====================================================================
def generate_figures(df: pd.DataFrame):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from sklearn.manifold import TSNE
    from sklearn.preprocessing import StandardScaler

    plt.rcParams.update({
        "font.size": 10, "axes.titlesize": 12,
        "axes.labelsize": 11, "figure.dpi": 300,
    })

    print(f"\n{'='*65}")
    print("Step 6: Figure Generation (6 figures)")
    print(f"{'='*65}")

    # ── Fig 1: Potency distribution ───────────────────
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].hist(df["pchembl_value"], bins=30, color="#2196F3",
                 edgecolor="white", alpha=0.85)
    med = df["pchembl_value"].median()
    axes[0].axvline(med, color="red", ls="--", lw=1.5,
                    label=f"Median = {med:.2f}")
    axes[0].set_xlabel("pChEMBL Value"); axes[0].set_ylabel("Count")
    axes[0].set_title("A) Distribution of EGFR Inhibitor Potency")
    axes[0].legend()

    axes[1].hist(df["standard_value"], bins=30, color="#FF9800",
                 edgecolor="white", alpha=0.85)
    axes[1].set_xlabel("IC₅₀ (nM)"); axes[1].set_ylabel("Count")
    axes[1].set_title("B) IC₅₀ Distribution (< 100 nM)")
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig1_potency_distribution.png",
                dpi=300, bbox_inches="tight")
    plt.close(); print("  ✓ Fig 1: Potency distribution")

    # ── Fig 2: Descriptor space ───────────────────────
    desc_cols = ["MW","LogP","TPSA","HBD","HBA","RotBonds"]
    thresholds = {"MW":500,"LogP":5,"TPSA":140,"HBD":5,"HBA":10,"RotBonds":10}

    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    c = df["pchembl_value"].values
    for i, col in enumerate(desc_cols):
        ax = axes[i//3, i%3]
        sc = ax.scatter(df[col], df["pchembl_value"], c=c,
                        cmap="RdYlGn", s=15, alpha=0.6, edgecolors="none")
        ax.set_xlabel(col); ax.set_ylabel("pChEMBL")
        ax.set_title(f"{col} vs Potency")
        if col in thresholds:
            ax.axvline(thresholds[col], color="red", ls=":", lw=1, alpha=0.7)
    plt.colorbar(sc, ax=axes, label="pChEMBL Value", shrink=0.6)
    fig.suptitle("Figure 2: Molecular Descriptor Space of EGFR Inhibitors",
                 fontsize=14, y=1.02)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig2_descriptor_space.png",
                dpi=300, bbox_inches="tight")
    plt.close(); print("  ✓ Fig 2: Descriptor space")

    # ── Fig 3: ADMET heatmap (top 15) ─────────────────
    top15 = df.head(15)
    admet_cols   = ["bbb_penetrant","cyp_inhibitor","herg_risk",
                    "ames_risk","oral_bioavailability","solubility_score"]
    admet_labels = ["BBB\npenetrant","CYP\ninhibitor","hERG\nrisk",
                    "Ames\nrisk","Oral\nbioavail.","Solubility\nscore"]

    mat = top15[admet_cols].values.astype(float)
    disp = mat.copy()
    disp[:, 4] = 1 - disp[:, 4]   # oral F 反転
    disp[:, 5] = 1 - disp[:, 5]   # sol 反転

    cmap = LinearSegmentedColormap.from_list(
        "admet", ["#4CAF50","#FFEB3B","#F44336"], N=256)

    fig, ax = plt.subplots(figsize=(10, 8))
    im = ax.imshow(disp, cmap=cmap, aspect="auto", vmin=0, vmax=1)
    ax.set_xticks(range(len(admet_labels)))
    ax.set_xticklabels(admet_labels, fontsize=9)
    ax.set_yticks(range(len(top15)))
    ax.set_yticklabels(
        [f"{r['molecule_chembl_id']}\n(MPO={r['mpo_score']:.3f})"
         for _, r in top15.iterrows()], fontsize=8)
    ax.set_title("Figure 3: ADMET Profile — Top 15 Candidates\n"
                 "(Green = Favorable, Red = Unfavorable)")
    for i in range(disp.shape[0]):
        for j in range(disp.shape[1]):
            ax.text(j, i, f"{mat[i,j]:.2f}", ha="center", va="center",
                    fontsize=8,
                    color="white" if disp[i,j]>0.6 else "black")
    plt.colorbar(im, ax=ax, label="Risk (Green→Low, Red→High)", shrink=0.6)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig3_admet_heatmap.png",
                dpi=300, bbox_inches="tight")
    plt.close(); print("  ✓ Fig 3: ADMET heatmap")

    # ── Fig 4: t-SNE chemical space ───────────────────
    feat_cols = ["MW","LogP","TPSA","HBD","HBA","RotBonds",
                 "RingCount","AromaticRings","FractionCSP3"]
    X = StandardScaler().fit_transform(df[feat_cols].fillna(0).values)
    perp = min(30, len(X)-1)
    emb = TSNE(n_components=2, perplexity=perp, random_state=42,
               max_iter=1000, init="pca").fit_transform(X)
    df["tsne_x"], df["tsne_y"] = emb[:,0], emb[:,1]

    top_idx = df.head(15).index
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))

    sc1 = axes[0].scatter(df["tsne_x"], df["tsne_y"],
          c=df["pchembl_value"], cmap="RdYlGn", s=20, alpha=0.7,
          edgecolors="none")
    axes[0].scatter(df.loc[top_idx,"tsne_x"], df.loc[top_idx,"tsne_y"],
          c="none", edgecolors="red", s=80, lw=2, label="Top 15")
    axes[0].set_xlabel("t-SNE 1"); axes[0].set_ylabel("t-SNE 2")
    axes[0].set_title("A) Colored by Potency (pChEMBL)")
    axes[0].legend(); plt.colorbar(sc1, ax=axes[0], label="pChEMBL")

    sc2 = axes[1].scatter(df["tsne_x"], df["tsne_y"],
          c=df["mpo_score"], cmap="viridis", s=20, alpha=0.7,
          edgecolors="none")
    axes[1].scatter(df.loc[top_idx,"tsne_x"], df.loc[top_idx,"tsne_y"],
          c="none", edgecolors="red", s=80, lw=2, label="Top 15")
    axes[1].set_xlabel("t-SNE 1"); axes[1].set_ylabel("t-SNE 2")
    axes[1].set_title("B) Colored by MPO Score")
    axes[1].legend(); plt.colorbar(sc2, ax=axes[1], label="MPO Score")

    fig.suptitle("Figure 4: t-SNE Chemical Space Mapping",
                 fontsize=14, y=1.02)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig4_tsne_chemical_space.png",
                dpi=300, bbox_inches="tight")
    plt.close(); print("  ✓ Fig 4: t-SNE chemical space")

    # ── Fig 5: MPO vs Activity ────────────────────────
    fig, ax = plt.subplots(figsize=(10, 7))
    sc = ax.scatter(df["activity_score"], df["mpo_score"],
                    c=df["admet_composite"], cmap="coolwarm",
                    s=25, alpha=0.7, edgecolors="none")
    ax.scatter(df.loc[top_idx,"activity_score"],
               df.loc[top_idx,"mpo_score"],
               c="none", edgecolors="black", s=100, lw=2,
               label="Top 15 Candidates")
    for _, r in df.head(5).iterrows():
        ax.annotate(r["molecule_chembl_id"],
                    (r["activity_score"], r["mpo_score"]),
                    fontsize=7, ha="left", va="bottom",
                    arrowprops=dict(arrowstyle="-", color="gray", lw=0.5))
    ax.set_xlabel("Activity Score (normalized pChEMBL)")
    ax.set_ylabel("MPO Score")
    ax.set_title("Figure 5: Activity vs MPO Score")
    ax.legend()
    plt.colorbar(sc, ax=ax, label="ADMET Composite")
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig5_mpo_vs_activity.png",
                dpi=300, bbox_inches="tight")
    plt.close(); print("  ✓ Fig 5: MPO vs Activity")

    # ── Fig 6: SAR boxplot ────────────────────────────
    df["is_top15"] = df["rank"] <= 15
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    cols6 = ["MW","LogP","TPSA","HBD","HBA","RotBonds"]
    for i, col in enumerate(cols6):
        ax = axes[i//3, i%3]
        d_top  = df.loc[ df["is_top15"], col].dropna()
        d_rest = df.loc[~df["is_top15"], col].dropna()
        bp = ax.boxplot([d_top, d_rest], labels=["Top 15","Others"],
                        patch_artist=True, widths=0.6)
        for patch, clr in zip(bp["boxes"], ["#4CAF50","#90A4AE"]):
            patch.set_facecolor(clr); patch.set_alpha(0.7)
        ax.set_ylabel(col)
        ax.set_title(f"{col}: Top 15 vs Others")
    fig.suptitle("Figure 6: SAR Summary — Descriptor Comparison",
                 fontsize=14, y=1.02)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig6_sar_summary.png",
                dpi=300, bbox_inches="tight")
    plt.close(); print("  ✓ Fig 6: SAR summary")

    return df


# =====================================================================
# Step 7 — SAR テキストサマリー
# =====================================================================
def sar_summary(df: pd.DataFrame) -> dict:
    print(f"\n{'='*65}")
    print("Step 7: SAR Summary")
    print(f"{'='*65}")

    top = df.head(15)
    rest = df.iloc[15:]

    s = {
        "n_total": len(df),
        "n_top15": 15,
        "top15": {
            "pchembl": {"mean": round(top["pchembl_value"].mean(),2),
                        "std":  round(top["pchembl_value"].std(),2)},
            "MW":  {"mean": round(top["MW"].mean(),1),
                    "std":  round(top["MW"].std(),1)},
            "LogP":{"mean": round(top["LogP"].mean(),2),
                    "std":  round(top["LogP"].std(),2)},
            "TPSA":{"mean": round(top["TPSA"].mean(),1),
                    "std":  round(top["TPSA"].std(),1)},
            "bbb_non_penetrant_pct": round((1-top["bbb_penetrant"].mean())*100,1),
            "cyp_non_inhibitor_pct": round((1-top["cyp_inhibitor"].mean())*100,1),
            "oral_bioavail_pct":     round(top["oral_bioavailability"].mean()*100,1),
            "low_toxicity_pct":      round((top["toxicity_score"]==0).mean()*100,1),
        },
        "rest": {
            "pchembl_mean": round(rest["pchembl_value"].mean(),2),
            "MW_mean":      round(rest["MW"].mean(),1),
            "LogP_mean":    round(rest["LogP"].mean(),2),
        },
    }
    with open(RES_DIR / "sar_summary.json", "w") as f:
        json.dump(s, f, indent=2)

    print(f"\n  Top-15 SAR:")
    for k in ["pchembl","MW","LogP","TPSA"]:
        v = s["top15"][k]
        print(f"    {k:<10}: {v['mean']} ± {v['std']}")
    for lbl in ["bbb_non_penetrant_pct","cyp_non_inhibitor_pct",
                "oral_bioavail_pct","low_toxicity_pct"]:
        print(f"    {lbl:<25}: {s['top15'][lbl]}%")

    return s


# =====================================================================
# Main
# =====================================================================
def main():
    print("="*70)
    print("Exp-02: EGFR Inhibitor Multi-Objective Screening Pipeline")
    print(f"Target : EGFR ({EGFR_TARGET})  |  IC50 < {IC50_THRESHOLD} nM")
    print(f"Time   : {datetime.now().isoformat()}")
    print("="*70)

    df_act  = fetch_egfr_activities()       # Step 1
    df_desc = compute_descriptors(df_act)   # Step 2
    df_filt = lipinski_filter(df_desc)      # Step 3
    df_admet = predict_admet(df_filt)       # Step 4
    df_rank = multi_objective_scoring(df_admet)  # Step 5
    df_viz  = generate_figures(df_rank)     # Step 6
    sar     = sar_summary(df_viz)           # Step 7

    print(f"\n{'='*70}")
    print("Pipeline complete!")
    print(f"  Results : {RES_DIR}")
    print(f"  Figures : {FIG_DIR}")
    print(f"{'='*70}")
    return df_viz, sar


if __name__ == "__main__":
    df_final, sar_result = main()
