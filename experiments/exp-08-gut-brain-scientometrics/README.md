# Exp-08: Gut–Brain Axis Scientometrics via PubMed × Semantic Scholar

## 概要

PubMed・Semantic Scholar・Europe PMC のメタデータを統合し、腸内細菌叢–脳軸（GBA）研究 2,000 論文（2010–2025）のサイエントメトリクス解析を実施。TF-IDF + LDA トピックモデリング、共著ネットワーク、MeSH 共起ネットワーク、引用バースト検出、国別生産性マッピング、研究ギャップ分析を含む 10 ステップパイプライン。

## Skills

| Skill | 用途 |
|-------|------|
| scientific-literature-search | PubMed E-utilities (esearch/efetch), 5 DB統合 |
| scientific-semantic-scholar | S2 Academic Graph API, 引用メトリクス |
| scientific-text-mining-nlp | TF-IDF + LDA トピックモデリング, NER |
| scientific-systematic-review | 系統的レビューフレームワーク |

## ToolUniverse Tools

- `PubMed_search_articles` — 文献検索（10,073 hits）
- `PubMed_get_article` — メタデータ取得（タイトル, 抄録, MeSH, 著者）
- `Semantic Scholar API` — 引用カウント, influential citations
- `Europe PMC REST API` — OA 可用性（19,030 OA hits）

## パイプライン構成

| Step | 処理 | 出力 |
|------|------|------|
| 1 | PubMed メタデータ取得 | step1_pubmed_metadata.csv |
| 2 | Semantic Scholar 引用情報 | step2_merged.csv |
| 3 | Europe PMC OA チェック | step3_europepmc_oa.csv |
| 4 | 指数トレンド分析 | fig1 + step4_yearly_trend.csv |
| 5 | TF-IDF + LDA (k=10) | fig2 + step5_topic_*.csv |
| 6 | 共著ネットワーク | fig3 + step6_top_authors.csv |
| 7 | MeSH 共起ネットワーク | fig4 + step7_mesh_counts.csv |
| 8 | 引用バースト検出 | fig5 + step8_*.csv |
| 9 | 国別研究生産性 | fig6 + step9_country_stats.csv |
| 10 | 研究ギャップ分析 | fig7 + step10_emerging_topics.csv |

## 主要結果

| 指標 | 値 |
|------|-----|
| 対象論文数 | 2,000 (of 10,073 total) |
| 期間 | 2010–2025 |
| 指数フィット | N(t) = 20.1·exp(0.194·t), R² = 0.991 |
| 倍増時間 | 3.6 年 |
| LDA トピック数 | 10 |
| 共著者数 | 374 (31 communities) |
| MeSH 用語数 | 29 unique |
| 引用バースト | 5 topics |
| 国数 | 18 |
| 研究ギャップ | 7 |
| 実行時間 | 36.0 秒 |

## 出力ファイル

```
exp-08-gut-brain-scientometrics/
├── run_experiment.py          # 10ステップパイプライン
├── paper.tex                  # Elsevier (elsarticle) 論文
├── paper.md                   # Markdown 版論文
├── README.md                  # 本ファイル
├── requirements.txt           # 依存パッケージ
├── figures/
│   ├── fig1_publication_trend.png
│   ├── fig2_topic_model.png
│   ├── fig3_coauthor_network.png
│   ├── fig4_mesh_network.png
│   ├── fig5_citation_burst.png
│   ├── fig6_country_map.png
│   └── fig7_research_gaps.png
└── results/
    ├── experiment_summary.json
    ├── step1_pubmed_metadata.csv
    ├── step2_merged.csv
    ├── step3_europepmc_oa.csv
    ├── step4_yearly_trend.csv
    ├── step5_topic_terms.csv
    ├── step5_topic_year.csv
    ├── step6_top_authors.csv
    ├── step7_mesh_counts.csv
    ├── step8_bursts.csv
    ├── step8_yearly_citations.csv
    ├── step9_country_stats.csv
    └── step10_emerging_topics.csv
```

## 実行方法

```bash
pip install -r requirements.txt
python run_experiment.py
```
