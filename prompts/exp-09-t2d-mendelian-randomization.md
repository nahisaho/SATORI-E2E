@workspace 以下の実験を実施して、Elsevier 書式の論文を作成。

## 実験番号: Exp-09
## タイトル: GWAS カタログ × Mendelian Randomization による 2 型糖尿病リスク因子の因果推論解析
## 使用スキル: scientific-gwas-catalog, scientific-causal-inference, scientific-epidemiology-public-health, scientific-bayesian-statistics
## 使用ツール: ToolUniverse — GWAS Catalog, OpenTargets Genetics, Ensembl, gnomAD, EFO
## 評価観点: ToolUniverse の遺伝統計ツール連携と因果推論ワークフロー自動化能力

### 目的
2 型糖尿病 (T2D) のリスク因子（BMI、脂質、血圧、炎症マーカー）について、GWAS データを用いた Mendelian Randomization (MR) 解析により、観察研究の交絡を排除した因果効果を推定する

### データ仕様
- GWAS Catalog: T2D (EFO_0001360) 関連バリアント (p < 5e-8)
- 曝露 GWAS: BMI, LDL-C, HDL-C, TG, SBP, CRP（各 GWAS サマリー統計量）
- OpenTargets Genetics: バリアント → 遺伝子マッピング (V2G)
- Ensembl: バリアントの機能アノテーション
- gnomAD: アレル頻度・LD 情報

### 解析ステップ
1. GWAS Catalog API で T2D 関連 SNPs を取得（p < 5e-8）
2. 各曝露（BMI, LDL-C 等）の操作変数 (IV) となる SNPs を選定
3. IV 選定基準: F-statistic > 10, LD clumping (r² < 0.01)
4. 逆分散加重法 (IVW) による MR 推定
5. 感度分析: MR-Egger, 加重中央値法, MR-PRESSO
6. 水平多面的効果の検定 (Egger intercept, Cochran's Q)
7. OpenTargets Genetics V2G で因果遺伝子の同定
8. Volcano Plot: 各リスク因子の因果効果サマリー
9. Leave-one-out 解析で影響力の強い IV の同定

### 期待成果
- 6 リスク因子の MR 因果効果推定表（IVW, MR-Egger, 中央値法）
- Forest Plot（SNP ごとの Wald 比推定値）
- Scatter Plot（SNP–曝露効果 vs SNP–アウトカム効果）
- Elsevier 形式の論文（Figure 6 枚以上、Supplementary Table 3 枚）
