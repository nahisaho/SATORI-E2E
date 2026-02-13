@workspace 以下の実験を実施して、Elsevier 書式の論文を作成。

## 実験番号: Exp-05
## タイトル: 臨床試験メタアナリシスと FDA 有害事象データベースによる GLP-1 受容体作動薬の安全性プロファイリング
## 使用スキル: scientific-clinical-trials-analytics, scientific-pharmacovigilance, scientific-meta-analysis, scientific-survival-clinical
## 使用ツール: ToolUniverse — ClinicalTrials, FDA Drug Label, FAERS, DailyMed, PharmGKB
## 評価観点: ToolUniverse の臨床・薬事データベース横断分析と薬剤安全性統合評価能力

### 目的
GLP-1 受容体作動薬（セマグルチド、リラグルチド、デュラグルチド、チルゼパチド）の臨床試験データと FDA 有害事象報告を統合解析し、副作用プロファイルの薬剤間比較と安全性シグナルの同定を行う

### データ仕様
- ClinicalTrials.gov: GLP-1 RA の Phase III/IV 試験（2018–2025, 完了済み）
- FDA FAERS: 各薬剤の有害事象報告（直近 5 年間）
- FDA Drug Label: 添付文書の警告・禁忌セクション
- DailyMed: 最新ラベル情報
- PharmGKB: 薬理ゲノミクスアノテーション

### 解析ステップ
1. ClinicalTrials API で GLP-1 RA の Phase III/IV 試験メタデータを取得
2. 試験デザイン（RCT vs 観察研究）・サンプルサイズ・主要評価項目を整理
3. FAERS から各薬剤の有害事象報告を取得、PRR (Proportional Reporting Ratio) を算出
4. FDA Drug Label から各薬剤の Black Box Warning・重大な警告を抽出
5. PharmGKB で薬物ゲノミクス関連バリアントを照会
6. 薬剤間の有害事象発生率比較（Forest Plot）
7. シグナル検出: PRR > 2, χ² > 4 の有害事象を安全性シグナルとして抽出
8. 膵炎・甲状腺がんリスクの時系列トレンド分析

### 期待成果
- GLP-1 RA 4 剤の安全性プロファイル比較表
- FAERS ベースの安全性シグナル一覧（PRR, ROR 付き）
- Forest Plot（有害事象発生率の薬剤間比較）
- Elsevier 形式の論文（Figure 5 枚以上、Table 3 枚）
