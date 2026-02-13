@workspace 以下の実験を実施して、Elsevier 書式の論文を作成。

## 実験番号: Exp-03
## タイトル: BRCA1/2 変異のゲノムワイド機能的アノテーションと臨床的意義の統合解析
## 使用スキル: scientific-cancer-genomics, scientific-variant-interpretation, scientific-gnomad-variants
## 使用ツール: ToolUniverse — ClinVar, gnomAD, CIViC, OpenTargets, Ensembl
## 評価観点: ToolUniverse のゲノミクス系ツール横断連携と変異解釈能力

### 目的
BRCA1/BRCA2 遺伝子上のミスセンス変異について、集団頻度・臨床的アノテーション・機能予測を統合し、VUS (Variant of Uncertain Significance) のリクラシフィケーションを試みる

### データ仕様
- 対象遺伝子: BRCA1 (ENSG00000012048), BRCA2 (ENSG00000139618)
- ClinVar から Pathogenic / Likely Pathogenic / VUS 変異を取得
- gnomAD v4 から集団アレル頻度を取得
- CIViC からエビデンスレベル付き臨床的解釈を取得

### 解析ステップ
1. ClinVar API で BRCA1/2 のミスセンス変異を分類別に取得
2. gnomAD で各変異の集団アレル頻度（全体・サブ集団別）を取得
3. AlphaMissense / SIFT / PolyPhen スコアを取得して機能予測比較
4. CIViC で臨床エビデンス（治療応答・予後）をマッピング
5. OpenTargets で疾患アソシエーションスコアを補完
6. 多層統合スコアによる VUS リクラシフィケーション提案
7. Lollipop プロットで BRCA1/2 タンパク質上の変異分布を可視化

### 期待成果
- BRCA1/2 変異統合アノテーション表（500+ 変異）
- VUS リクラシフィケーション候補リスト
- タンパク質ドメイン上の変異分布図
- Elsevier 形式の論文（Figure 5 枚以上、Supplementary Table 2 枚）
