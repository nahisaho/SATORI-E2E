@workspace 以下の実験を実施して、Elsevier 書式の論文を作成。

## 実験番号: Exp-06
## タイトル: STRING × Reactome ネットワーク解析によるアルツハイマー病関連パスウェイの階層的モジュール分解
## 使用スキル: scientific-network-analysis, scientific-pathway-enrichment, scientific-string-network-api, scientific-reactome-pathways
## 使用ツール: ToolUniverse — STRING, Reactome, OpenTargets, UniProt, GO (OLS)
## 評価観点: ToolUniverse のネットワーク・パスウェイ解析ツール連携とシステム生物学的統合能力

### 目的
アルツハイマー病（AD）関連遺伝子の タンパク質相互作用ネットワーク（PPI）を構築し、モジュール解析とパスウェイエンリッチメントにより病態メカニズムの階層構造を明らかにする

### データ仕様
- OpenTargets: AD (EFO_0000249) アソシエーションスコア > 0.5 の遺伝子（≈ 100–200 遺伝子）
- STRING: confidence score > 0.7 の PPI エッジ
- Reactome: パスウェイエンリッチメント (FDR < 0.05)
- GO (Gene Ontology): BP, MF, CC のエンリッチメント

### 解析ステップ
1. OpenTargets API で AD 関連遺伝子をアソシエーションスコア順に取得
2. STRING API で PPI ネットワークを構築 (confidence > 0.7)
3. ネットワーク基本統計量（ノード数、エッジ数、平均次数、クラスタリング係数）を算出
4. Louvain 法によるコミュニティ検出でモジュール分解
5. 各モジュールに対して Reactome パスウェイエンリッチメント解析
6. GO エンリッチメント（BP, MF, CC）で機能アノテーション
7. ハブ遺伝子（次数中心性 Top 10）の同定と文献的検証
8. ネットワーク可視化: モジュール色分け、エッジ太さ = confidence

### 期待成果
- AD PPI ネットワーク図（モジュール色分け付き）
- モジュール別 Reactome エンリッチメント表
- ハブ遺伝子ランキング（次数中心性、媒介中心性）
- Elsevier 形式の論文（Figure 5 枚、Supplementary Figure 2 枚）
