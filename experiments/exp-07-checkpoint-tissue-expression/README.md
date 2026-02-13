# Exp-07: Immune Checkpoint Tissue Expression Profiling

## GTEx × HPA Multi-omics Integration

### Overview

Pan-tissue expression atlas of six immune checkpoint genes (*PDCD1*, *CD274*,
*CTLA4*, *LAG3*, *HAVCR2*, *TIGIT*) integrating GTEx RNA-seq transcriptomics
(28 tissues, 948 donors) with Human Protein Atlas immunohistochemistry (13 tissues).

### Target Genes

| Gene | Protein | Ensembl ID | Therapeutic Relevance |
|------|---------|------------|----------------------|
| PDCD1 | PD-1 | ENSG00000188389 | Nivolumab, Pembrolizumab |
| CD274 | PD-L1 | ENSG00000120217 | Atezolizumab, Durvalumab |
| CTLA4 | CTLA-4 | ENSG00000163599 | Ipilimumab, Tremelimumab |
| LAG3 | LAG-3 | ENSG00000089692 | Relatlimab |
| HAVCR2 | TIM-3 | ENSG00000135077 | Cobolimab (Phase II) |
| TIGIT | TIGIT | ENSG00000181847 | Tiragolumab (Phase III) |

### Pipeline (8 Steps)

1. **GTEx V2 API** — Median TPM across 28 tissues (168 gene-tissue pairs)
2. **HPA JSON API** — IHC grading + RNA nTPM (78 gene-tissue pairs)
3. **RNA–Protein Correlation** — Spearman ρ per gene (mean ρ = 0.925)
4. **Hierarchical Clustering** — Ward's method → 4 tissue clusters
5. **Immune vs Non-immune** — Mann–Whitney U test (all p < 0.001)
6. **Ensembl Isoforms** — Transcript diversity (5–13 per gene)
7. **TCGA Tumour Context** — 7 cancer types, literature-based
8. **Figure Generation** — 7 main figures + 1 supplementary

### Key Findings

- **22.2× enrichment** of CTLA4 in immune tissues (most restricted)
- **3.3× enrichment** of CD274 in immune tissues (most broadly expressed)
- **Mean Spearman ρ = 0.925** RNA–protein concordance across all genes
- **4 tissue clusters**: brain/muscle, metabolic, lymphoid, mucosal barrier
- All 6 genes: immune enrichment p < 0.001 (Mann–Whitney U)

### APIs Used

| API | Endpoint | Purpose |
|-----|----------|---------|
| GTEx Portal V2 | `gtexportal.org/api/v2/expression/medianGeneExpression` | Tissue RNA-seq TPM |
| Human Protein Atlas | `proteinatlas.org/{ensembl}.json` | IHC + RNA nTPM |
| Ensembl REST | `rest.ensembl.org/lookup/id/{ensembl}` | Transcript isoforms |

### Output

```
results/
├── experiment_summary.json
├── step1_gtex_expression.csv        (168 gene-tissue pairs)
├── step2_hpa_expression.csv         (78 gene-tissue pairs)
├── step3_rna_protein_correlation.csv (6 genes)
├── step4_expression_matrix.csv      (28 × 6 matrix)
├── step5_immune_comparison.csv      (6 genes)
├── step6_isoforms.csv               (49 transcripts)
└── step7_tcga_comparison.csv        (42 gene-cancer pairs)

figures/
├── fig1_gtex_heatmap.png
├── fig2_dendrogram.png
├── fig3_tissue_barplot.png
├── fig4_immune_boxplot.png
├── fig5_hpa_ihc.png
├── fig6_correlation_isoforms.png
├── fig7_tcga_heatmap.png
└── figS1_gene_correlation.png
```

### Usage

```bash
pip install -r requirements.txt
python run_experiment.py
```

### Execution Time

~24 seconds (including API calls with fallback)

### Statistical Methods

- **Spearman rank correlation** — RNA–protein concordance
- **Ward's hierarchical clustering** — Tissue grouping (Euclidean distance)
- **Mann–Whitney U test** — Immune vs non-immune comparison
- **Fold change** — Ratio of immune to non-immune group means
