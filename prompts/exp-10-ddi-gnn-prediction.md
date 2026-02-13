@workspace 以下の実験を実施して、Elsevier 書式の論文を作成。

## 実験番号: Exp-10
## タイトル: FDA 有害事象データと DrugBank 構造情報を用いた薬物間相互作用の Graph Neural Network 予測
## 使用スキル: scientific-graph-neural-networks, scientific-deep-learning, scientific-pharmacovigilance, scientific-drugbank-resources
## 使用ツール: ToolUniverse — FAERS, DrugBank (DGIdb), FDA Drug Label, ChEMBL, PubChem
## 評価観点: Satori の深層学習スキルと ToolUniverse の薬事データベース連携による end-to-end AI 予測パイプライン構築能力

### 目的
FDA 有害事象報告 (FAERS) から抽出した薬物間相互作用 (DDI) ペアと DrugBank の化学構造・標的情報を統合し、Graph Neural Network (GNN) による DDI 予測モデルを構築・評価する

### データ仕様
- FAERS: 多剤併用で有害事象が報告された薬物ペア（≈ 5,000 ペア）
- DrugBank / DGIdb: 薬物–標的相互作用情報
- ChEMBL: 化合物の分子記述子・アッセイ活性
- PubChem: 分子フィンガープリント (Morgan FP, 2048 bit)
- FDA Drug Label: 併用禁忌情報（正解ラベル参考）

### 解析ステップ
1. FAERS API で多剤併用有害事象レポートを取得、PRR で DDI シグナル抽出
2. DrugBank / DGIdb で薬物–標的ネットワークを構築
3. PubChem / ChEMBL で各薬物の分子記述子・フィンガープリントを取得
4. 異種ネットワーク構築: 薬物ノード（特徴: FP + 記述子） + 標的ノード + DDI エッジ
5. GNN モデル設計: GAT (Graph Attention Network) 2 層 + MLP 分類器
6. ベースラインモデル: ロジスティック回帰, Random Forest, XGBoost
7. 5-fold CV で AUC-ROC, AUC-PR, F1-score を比較
8. GNNExplainer による予測根拠（重要サブグラフ）の可視化
9. FDA Drug Label の併用禁忌と予測結果の整合性検証

### 期待成果
- DDI 予測モデル性能比較表（GNN vs 従来手法）
- ROC 曲線・PR 曲線の比較図
- GNNExplainer によるサブグラフ解釈図
- 薬物–薬物–標的三者関係ネットワーク図
- Elsevier 形式の論文（Figure 7 枚以上、Table 3 枚）
