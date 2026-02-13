@workspace 以下の実験を実施して、Elsevier 書式の論文を作成。

## 実験番号: Exp-08
## タイトル: PubMed × Semantic Scholar テキストマイニングによる腸内細菌叢–脳軸研究のサイエントメトリクス解析
## 使用スキル: scientific-literature-search, scientific-semantic-scholar, scientific-text-mining-nlp, scientific-systematic-review
## 使用ツール: ToolUniverse — PubMed, Semantic Scholar, Europe PMC, OpenAlex, CrossRef
## 評価観点: ToolUniverse の文献検索・NLP 系ツール横断連携とメタサイエンス分析能力

### 目的
腸内細菌叢–脳軸（Gut-Brain Axis）研究の出版動向を定量的に分析し、研究トピックの時系列変遷、主要研究グループの同定、および未探索領域の特定を行う

### データ仕様
- PubMed 検索クエリ: "gut-brain axis" OR "microbiome brain" OR "gut microbiota neurological"
- 期間: 2010–2025
- 取得上限: 2,000 論文のメタデータ
- Semantic Scholar: 引用ネットワーク情報
- OpenAlex: 著者アフィリエーション・助成金情報

### 解析ステップ
1. PubMed API で文献メタデータ（タイトル、要旨、著者、MeSH、年度）を取得
2. Semantic Scholar API で引用数・被引用数・影響力スコアを取得
3. Europe PMC で全文アクセス可能論文のテキストを取得
4. 年度別出版数の時系列トレンド分析（指数フィッティング）
5. TF-IDF + LDA によるトピックモデリング（k=8–12 トピック）
6. 共著ネットワーク構築と主要研究クラスターの同定
7. MeSH ターム共起ネットワークによる研究テーママッピング
8. 引用バースト検出による新興トピックの同定
9. 国・機関別の研究生産性マップ

### 期待成果
- 出版トレンド図（2010–2025）
- トピックモデル可視化（pyLDAvis 風）
- 共著ネットワーク図
- 研究ギャップ分析レポート
- Elsevier 形式の論文（Figure 6 枚以上）
