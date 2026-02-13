# Exp-03: BRCA1/2 Variant Functional Annotation & Clinical Significance Integration

## Overview
BRCA1/BRCA2 遺伝子上のミスセンス変異について、ClinVar・gnomAD・Ensembl VEP・
CIViC・OpenTargets の 5 データベースを統合し、VUS リクラシフィケーションを試みる。

## Skills
- `scientific-cancer-genomics` — がんゲノミクス統合解析
- `scientific-variant-interpretation` — ACMG バリアント解釈
- `scientific-gnomad-variants` — gnomAD 集団頻度・遺伝子制約

## Pipeline Steps
1. **ClinVar** — BRCA1/2 ミスセンス変異の分類別取得
2. **Ensembl VEP** — SIFT / PolyPhen / AlphaMissense 機能予測
3. **gnomAD** — 遺伝子制約スコア (pLI / LOEUF)
4. **CIViC** — 臨床エビデンスマッピング
5. **OpenTargets** — 疾患アソシエーションスコア
6. **統合スコアリング** — 多層統合 + VUS リクラシフィケーション
7. **可視化** — Lollipop プロット + 6 枚の Figure

## Usage
```bash
cd experiments/exp-03-brca-variants
python run_screening.py
```

## Outputs
- `results/` — CSV/JSON データ (統合アノテーション表、VUS リクラシフィケーション)
- `figures/` — PNG 図版 6 枚 (300 DPI)
- `paper.tex` — Elsevier elsarticle 形式 LaTeX 論文
- `paper.md`  — Markdown 版
