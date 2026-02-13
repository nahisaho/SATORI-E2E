# Exp-05: GLP-1 Receptor Agonist Safety Profiling

## Overview
Clinical trial meta-analysis and FDA adverse event database integration
for comprehensive safety profiling of GLP-1 receptor agonists
(semaglutide, liraglutide, dulaglutide, tirzepatide).

## Skills Used
- `scientific-clinical-trials-analytics` — ClinicalTrials.gov API v2 search
- `scientific-pharmacovigilance` — FAERS disproportionality analysis (PRR/ROR/IC)
- `scientific-meta-analysis` — Forest plot, risk ratio comparison
- `scientific-survival-clinical` — NNH calculation, safety statistics

## Tools Used (ToolUniverse)
- `clinical_trials_search` — Phase III/IV trial retrieval
- `FAERS_rollup_meddra_hierarchy` — MedDRA PT-level AE counts
- `FAERS_compare_drugs` — Pairwise drug safety comparison
- `FDA_get_drug_names_by_boxed_warning` — BBW extraction
- `fda_pharmacogenomic_biomarkers` — PGx biomarker lookup
- `PharmGKB_search_drugs` — Drug-gene associations

## Pipeline Steps
1. ClinicalTrials.gov API → Phase III/IV completed trials
2. Trial design summary (enrollment, phases)
3. FAERS disproportionality analysis (PRR, ROR, IC, χ²)
4. FDA Drug Label Black Box Warning extraction
5. PharmGKB pharmacogenomics annotations
6. Comparative safety (RR vs placebo, NNH)
7. Signal detection consensus (PRR≥2 + χ²≥4)
8. Figure & table generation (7 figures)

## Running
```bash
pip install -r requirements.txt
python run_experiment.py
```

## Output
- `results/` — CSV files for each step
- `figures/` — 7 publication-quality figures (PNG, 300 DPI)
- `paper.tex` — Elsevier-format LaTeX manuscript
- `paper.md` — Markdown version of the paper
