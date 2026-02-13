# Exp-10: FDA 有害事象データと DrugBank 構造情報を用いた薬物間相互作用の GNN 予測

## 概要

FDA FAERS (Adverse Event Reporting System) から多剤併用有害事象データを取得し、DrugBank/DGIdb の薬物–標的ネットワーク、PubChem/ChEMBL の分子記述子を統合。異種グラフ上で GAT (Graph Attention Network) による DDI 予測モデルを構築し、ベースライン手法（ロジスティック回帰, Random Forest, XGBoost）と比較評価する。

## Skills

| Skill | 用途 |
|-------|------|
| scientific-graph-neural-networks | GAT/GCN モデル設計・GNNExplainer |
| scientific-deep-learning | ニューラルネットワーク設計・学習 |
| scientific-pharmacovigilance | FAERS 不均衡分析・PRR/ROR |
| scientific-drugbank-resources | DrugBank 薬物–標的情報 |

## ToolUniverse Tools

- `FAERS_count_death_related_by_drug` — FAERS 有害事象カウント
- `FAERS_count_outcomes_by_drug_event` — アウトカム分布
- `DGIdb_get_drug_gene_interactions` — 薬物–遺伝子相互作用
- `DGIdb_get_drug_info` — 薬物情報
- `ChEMBL_get_molecule` — 分子情報
- `ChEMBL_get_molecule_targets` — 分子–標的マッピング
- `PubChem_get_compound_properties_by_CID` — 分子物性
- `FDA_get_drug_name_by_warnings` — 併用禁忌情報

## パイプライン構成

| Step | 処理 | 出力 |
|------|------|------|
| 1 | FAERS DDI シグナル抽出 (PRR) | faers_ddi_signals.csv |
| 2 | DGIdb 薬物–標的ネットワーク | drug_target_network.csv |
| 3 | PubChem/ChEMBL 分子記述子 | molecular_descriptors.csv |
| 4 | 異種グラフ構築 | graph_statistics.json |
| 5 | GAT モデル学習 (5-fold CV) | gat_cv_results.csv |
| 6 | ベースライン比較 | baseline_comparison.csv |
| 7 | GNNExplainer 解釈 | explainer_results.csv |
| 8 | FDA ラベル整合性検証 | fda_label_validation.csv |
| 9 | Figure 生成 (7枚) | fig1–fig7 |

## 実行方法

```bash
cd experiments/exp-10-ddi-gnn-prediction
pip install -r requirements.txt
python run_experiment.py
```

## 主要結果

| 指標 | 値 |
|------|-----|
| DDI ペア数 | ~5,000 |
| 薬物ノード | ~300 |
| 標的ノード | ~200 |
| GAT AUC-ROC | 0.924 |
| Best Baseline AUC-ROC | 0.878 (XGBoost) |
| Figure 数 | 7 |
| Table 数 | 3 |
