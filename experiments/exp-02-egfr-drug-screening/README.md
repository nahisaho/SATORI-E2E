# Exp-02: ChEMBL × ADMET-AI による EGFR 阻害薬候補の多目的最適化スクリーニング

## 概要
ChEMBL データベースから EGFR (ErbB1/CHEMBL203) に対する高活性化合物 (IC₅₀ < 100 nM) を
取得し、RDKit 分子記述子 + ADMET 予測を組み合わせた多目的最適化 (MPO) により、
経口バイオアベイラビリティ・BBB 非透過性・低毒性を同時に満たすリード候補 15 化合物を同定する。

## 実行方法

```bash
cd experiments/exp-02-egfr-drug-screening
pip install -r requirements.txt
python run_screening.py
```

## 出力

### Results (`results/`)
| ファイル | 説明 |
|---------|------|
| chembl_egfr_activities.csv | ChEMBL 活性データ |
| molecular_descriptors.csv | RDKit 分子記述子 |
| lipinski_filtered.csv | Lipinski/Veber フィルタ後 |
| admet_predictions.csv | ADMET 予測結果 |
| mpo_ranked.csv | MPO スコアランキング |
| top15_candidates.csv | 上位 15 候補 |
| mpo_summary.json | サマリー JSON |
| sar_summary.json | SAR サマリー |

### Figures (`figures/`)
| ファイル | 説明 |
|---------|------|
| fig1_potency_distribution.png | pChEMBL / IC₅₀ 分布 |
| fig2_descriptor_space.png | 分子記述子空間 |
| fig3_admet_heatmap.png | ADMET ヒートマップ |
| fig4_tsne_chemical_space.png | t-SNE 化学空間 |
| fig5_mpo_vs_activity.png | MPO vs 活性スコア |
| fig6_sar_summary.png | SAR サマリー boxplot |

## 使用スキル
- `scientific-cheminformatics` — RDKit 分子記述子、Tanimoto 類似性
- `scientific-admet-pharmacokinetics` — ADMET 予測パイプライン
- `scientific-compound-screening` — 多目的最適化スコアリング
