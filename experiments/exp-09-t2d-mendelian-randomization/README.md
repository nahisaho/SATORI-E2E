# Exp-09: GWAS Catalog × Mendelian Randomization による 2 型糖尿病リスク因子の因果推論解析

## 概要

GWAS Catalog から 2 型糖尿病 (T2D; EFO_0001360) の関連バリアントを取得し、6 つのリスク因子（BMI, LDL-C, HDL-C, TG, SBP, CRP）について Mendelian Randomization (MR) 解析を実施。逆分散加重法 (IVW)、MR-Egger、加重中央値法、MR-PRESSO による感度分析で因果効果を推定する。

## Skills

| Skill | 用途 |
|-------|------|
| scientific-gwas-catalog | GWAS Catalog API による T2D 関連 SNP 取得 |
| scientific-causal-inference | MR 因果推論フレームワーク |
| scientific-epidemiology-public-health | リスク指標算出・疫学デザイン |
| scientific-bayesian-statistics | ベイズ推定・事後分布解析 |

## ToolUniverse Tools

- `gwas_get_associations_for_trait` — T2D 関連バリアント取得
- `gwas_get_snp_by_id` — SNP 詳細情報
- `OpenTargets_get_asso_targ_by_dise_efoI` — V2G 遺伝子マッピング
- `ensembl_get_variation` — バリアント機能アノテーション
- `gnomad_search_variants` / `gnomad_get_variant` — アレル頻度

## パイプライン構成

| Step | 処理 | 出力 |
|------|------|------|
| 1 | GWAS Catalog T2D SNP 取得 | gwas_t2d_snps.csv |
| 2 | 曝露 GWAS IV 選定 | exposure_ivs.csv |
| 3 | IV 品質管理 (F-stat, LD) | iv_quality.csv |
| 4 | IVW MR 推定 | mr_ivw_results.csv |
| 5 | 感度分析 (Egger, 中央値, PRESSO) | mr_sensitivity.csv |
| 6 | 多面的効果検定 | pleiotropy_tests.csv |
| 7 | V2G 因果遺伝子同定 | v2g_genes.csv |
| 8 | Forest Plot / Scatter Plot | fig1–fig6 |
| 9 | Leave-one-out 解析 | loo_results.csv |

## 実行方法

```bash
cd experiments/exp-09-t2d-mendelian-randomization
pip install -r requirements.txt
python run_experiment.py
```

## 主要結果

| 指標 | 値 |
|------|-----|
| T2D 関連 SNP 数 | ~200 (p < 5e-8) |
| リスク因子数 | 6 |
| MR 手法 | IVW, MR-Egger, 加重中央値, MR-PRESSO |
| Figure 数 | 6 |
| Supplementary Table 数 | 3 |
