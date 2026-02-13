@workspace 以下の実験を実施して、Elsevier 書式の論文を作成。

## 実験番号: Exp-02
## タイトル: ChEMBL × ADMET-AI による EGFR 阻害薬候補の多目的最適化スクリーニング
## 使用スキル: scientific-cheminformatics, scientific-admet-pharmacokinetics, scientific-compound-screening
## 使用ツール: ToolUniverse — ChEMBL, ADMETAI, PubChem, DGIdb
## 評価観点: ToolUniverse の創薬系ツール連携と ADMET 予測精度

### 目的
ChEMBL データベースから EGFR (ErbB1) に対する既知活性化合物を取得し、ADMET-AI による薬物動態予測を組み合わせて、経口バイオアベイラビリティ・BBB 非透過性・低毒性を同時に満たすリード候補を同定する

### データ仕様
- ChEMBL ターゲット: EGFR (CHEMBL203)
- 活性閾値: IC50 < 100 nM
- 取得上限: 500 化合物
- ADMET 予測項目: BBB, CYP 阻害, 水溶性, 毒性, バイオアベイラビリティ

### 解析ステップ
1. ChEMBL API で EGFR 活性化合物を取得（IC50 < 100 nM）
2. RDKit で分子記述子（MW, LogP, TPSA, HBD, HBA, RotBonds）を算出
3. Lipinski Rule of Five フィルタリング
4. ADMET-AI で BBB 透過性・CYP 阻害・毒性・溶解性を一括予測
5. 多目的スコアリング（活性 × ADMET プロファイル）
6. t-SNE による化学空間上でのリード候補の位置づけ可視化
7. 上位候補の構造活性相関 (SAR) サマリー

### 期待成果
- EGFR 阻害薬 ADMET プロファイル比較表
- 多目的最適化による上位 15 候補リスト
- 化学空間マッピング図（承認薬 vs 候補）
- Elsevier 形式の論文（Figure 5 枚以上）
