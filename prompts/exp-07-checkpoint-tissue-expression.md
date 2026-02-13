@workspace 以下の実験を実施して、Elsevier 書式の論文を作成。

## 実験番号: Exp-07
## タイトル: GTEx × Human Protein Atlas による組織特異的遺伝子発現パターンのマルチオミクス統合解析
## 使用スキル: scientific-gtex-tissue-expression, scientific-human-protein-atlas, scientific-gene-expression-transcriptomics, scientific-multi-omics
## 使用ツール: ToolUniverse — GTEx V2, HPA (Human Protein Atlas), Ensembl, UniProt, CELLxGENE
## 評価観点: ToolUniverse のトランスクリプトミクス・プロテオミクスツール連携と組織横断比較能力

### 目的
免疫チェックポイント遺伝子群 (PD-1, PD-L1, CTLA-4, LAG-3, TIM-3, TIGIT) の組織特異的発現パターンを RNA-seq (GTEx) とタンパク質発現 (HPA) の両面から統合解析し、腫瘍免疫微小環境の理解に資するデータを提供する

### データ仕様
- 対象遺伝子: PDCD1, CD274, CTLA4, LAG3, HAVCR2, TIGIT
- GTEx V2: 54 組織・17,000+ サンプルの RNA-seq 発現量 (TPM)
- HPA: 組織・細胞レベルの IHC タンパク質発現データ
- CELLxGENE: シングルセルレベルの発現比較（参考）

### 解析ステップ
1. GTEx V2 API で 6 遺伝子 × 54 組織の中央値 TPM を取得
2. HPA API で同遺伝子の組織別・細胞別タンパク質発現レベルを取得
3. RNA–タンパク質発現の相関解析（Spearman 相関）
4. 組織間クラスタリング（階層的クラスタリング, Ward 法）
5. 免疫関連組織 vs 非免疫組織での発現比較 (Mann-Whitney U)
6. ヒートマップ: 遺伝子 × 組織 発現量マトリクス
7. Ensembl で各遺伝子のアイソフォーム情報を取得、主要アイソフォーム特定
8. 腫瘍組織 (TCGA 由来) との比較考察

### 期待成果
- 6 遺伝子 × 54 組織の RNA / タンパク質発現統合マトリクス
- RNA–タンパク質相関散布図
- 組織クラスタリングデンドログラム
- Elsevier 形式の論文（Figure 6 枚以上）
