# Exp-06: STRING × Reactome ネットワーク解析によるアルツハイマー病関連パスウェイの階層的モジュール分解

## Overview

アルツハイマー病（AD）関連遺伝子のタンパク質相互作用ネットワーク（PPI）を構築し、Louvain法によるモジュール分解とReactome/GOパスウェイエンリッチメントにより病態メカニズムの階層構造を明らかにする。

## Skills Used

| Skill | Purpose |
|---|---|
| scientific-network-analysis | NetworkX によるグラフ構築、中心性解析、コミュニティ検出 |
| scientific-pathway-enrichment | Reactome/GO 富化解析 (ORA) |
| scientific-string-network-api | STRING v12 PPI API |
| scientific-reactome-pathways | Reactome Content Service REST API |

## ToolUniverse Tools

| Tool | Role |
|---|---|
| OpenTargets_get_asso_targ_by_dise_efoI | AD 関連遺伝子取得 |
| STRING_get_protein_interactions | PPI ネットワーク構築 |
| Reactome_map_uniprot_to_pathways | パスウェイマッピング |
| enrichr_gene_enrichment_analysis | GO/Reactome エンリッチメント |
| humanbase_ppi_analysis | 脳組織特異的 PPI |

## Pipeline

```
Step 1: OpenTargets GraphQL → AD genes (score ≥ 0.5)
Step 2: STRING API → PPI network (confidence > 0.7)
Step 3: NetworkX → network statistics
Step 4: Louvain → community detection (6 modules)
Step 5: Reactome Analysis Service → pathway enrichment
Step 6: Enrichr → GO enrichment (BP, MF, CC)
Step 7: Centrality analysis → hub genes (Top 10)
Step 8: matplotlib/seaborn → 5 Figures + 2 Supp Figures
```

## Running

```bash
cd experiments/exp-06-alzheimer-network-pathway
pip install -r requirements.txt
python run_experiment.py
```

## Results Summary

| Metric | Value |
|---|---|
| Input genes | 100 (AD score ≥ 0.5) |
| Network nodes | 82 |
| Network edges | 591 |
| Network density | 0.178 |
| Avg clustering | 0.588 |
| Modules (Louvain) | 6 |
| Modularity Q | 0.234 |
| Reactome pathways (FDR<0.05) | 22 |
| GO terms significant | 15 |
| Top hub gene | TP53 (degree=50, betweenness=0.166) |

## Key Findings

1. **6つの機能モジュール**: Amyloid–tau core, NF-κB/apoptosis, PI3K–AKT–mTOR, MAPK/growth factor, JAK–STAT/cytokine, BMP developmental
2. **TP53がマスターハブ**: degree=50, betweenness=0.166 で複数モジュールを橋渡し
3. **モジュール特異的パスウェイ**: 各モジュールに固有のReactomeパスウェイエンリッチメント
4. **スモールワールド特性**: diameter=4, avg path=2.08
