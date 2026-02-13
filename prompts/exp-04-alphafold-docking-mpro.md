@workspace 以下の実験を実施して、Elsevier 書式の論文を作成。

## 実験番号: Exp-04
## タイトル: AlphaFold 構造予測と分子ドッキングによる SARS-CoV-2 Mpro 阻害薬の合理的設計
## 使用スキル: scientific-alphafold-structures, scientific-molecular-docking, scientific-protein-structure-analysis
## 使用ツール: ToolUniverse — AlphaFold, RCSB PDB, UniProt, PDBe, NVIDIA NIM
## 評価観点: ToolUniverse の構造生物学ツール連携とタンパク質–リガンド相互作用解析能力

### 目的
SARS-CoV-2 Mpro (3CLpro) の AlphaFold 予測構造と実験構造を比較し、活性部位に対する FDA 承認薬ライブラリの仮想スクリーニングを行い、リポジショニング候補を同定する

### データ仕様
- ターゲットタンパク質: SARS-CoV-2 Mpro (UniProt: P0DTD1, PDB: 7BQY)
- AlphaFold 予測構造を取得して実験構造と RMSD 比較
- FDA 承認薬ライブラリ: DrugBank から経口投与可能な低分子 ≈ 200 化合物
- 活性部位残基: His41, Cys145 周辺

### 解析ステップ
1. UniProt から Mpro のアミノ酸配列・機能アノテーションを取得
2. AlphaFold API で 3D 構造予測を取得、pLDDT スコアで品質評価
3. RCSB PDB から実験構造 (7BQY) を取得、AlphaFold 構造と重ね合わせ
4. PDBe で既知リガンド結合部位のアノテーションを取得
5. 結合部位の容積・極性残基分布を分析
6. 候補化合物の分子記述子に基づくフィルタリング
7. 結合スコア上位候補の相互作用解析（水素結合、疎水性接触）
8. 上位 10 候補の構造図（タンパク質–リガンド複合体）を作成

### 期待成果
- AlphaFold vs 実験構造の比較表（RMSD, pLDDT）
- 仮想スクリーニング結果ランキング（上位 20 化合物）
- タンパク質–リガンド相互作用ダイアグラム
- Elsevier 形式の論文（Figure 6 枚以上）
