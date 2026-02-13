# Scientometric Landscape of Gut–Brain Axis Research (2010–2025)

**A Text-Mining and Network-Analytic Assessment via PubMed, Semantic Scholar, and Europe PMC**

SATORI-Agent · ToolUniverse Collaborative  
*Scientometrics*

---

## Abstract

**Background:** The gut–brain axis (GBA) has emerged as a rapidly expanding trans-disciplinary field bridging gastroenterology, neuroscience, microbiology, and immunology. Despite exponential publication growth, no comprehensive scientometric mapping spanning 2010–2025 has integrated multi-database metadata with topic modelling and network analytics.

**Methods:** We retrieved metadata for 2,000 GBA-related articles (2010–2025) using PubMed E-utilities (esearch/efetch), enriched with Semantic Scholar citation metrics and Europe PMC open-access flags. Analyses comprised: (1) exponential trend fitting, (2) TF-IDF/LDA topic modelling (k = 10), (3) co-authorship network analysis (greedy modularity), (4) MeSH co-occurrence network with betweenness centrality, (5) citation burst detection, (6) country-level productivity mapping, and (7) research gap identification via recency ratios.

**Results:** Publication volume followed an exponential trajectory: N(t) = 20.1·exp(0.194·(t − 2010)) (R² = 0.991; doubling time Td = 3.6 years). Ten LDA topics captured the thematic landscape, including "autism spectrum disorder" (T5), "short-chain fatty acids" (T8), and "germ-free mice" (T9). The co-authorship network (374 unique authors, 31 communities) revealed distinct clusters. MeSH co-occurrence had 29 unique terms with "Gastrointestinal Microbiome" as the dominant hub. Citation bursts highlighted T5 (+433% in 2013) and T8 (+400% in 2020). China (31.0%) and the United States (17.2%) led global output. Seven research gaps were identified, with "Neuroimaging × Microbiome" (severity 0.85) as the most critical.

**Conclusions:** GBA research exhibits sustained exponential growth with diversifying sub-topics. The identified gaps—particularly in mechanistic human studies and neuroimaging–microbiome integration—provide a roadmap for future research priorities.

**Keywords:** gut–brain axis, scientometrics, text mining, topic modelling, co-authorship network, PubMed, Semantic Scholar

---

## 1. Introduction

The gut–brain axis describes bidirectional communication between the gastrointestinal tract and the central nervous system, mediated by neural (vagus nerve), endocrine (HPA axis), immune (cytokines), and metabolic (short-chain fatty acids, tryptophan metabolites) pathways [1].

### 1.1 Explosive Growth of GBA Research
Over the past decade, GBA research has expanded from a niche gastroenterology topic to a trans-disciplinary field spanning neuroscience, psychiatry, immunology, and microbiology. PubMed currently indexes over 10,000 articles matching "gut–brain axis" or "microbiome brain" queries, yet the scientometric structure of this corpus remains under-characterised.

### 1.2 Limitations of Prior Bibliometric Studies
Previous bibliometric analyses of GBA literature have typically been limited to single databases, short time windows, or restricted to descriptor-level co-word analysis without latent topic modelling [2].

### 1.3 Objectives
This study aims to: (1) quantify publication and citation trends, (2) identify latent research topics via TF-IDF/LDA, (3) map co-authorship and MeSH co-occurrence networks, (4) detect citation bursts, (5) assess country-level productivity, and (6) identify research gaps.

---

## 2. Methods

### 2.1 Data Acquisition
Article metadata were retrieved from PubMed using NCBI E-utilities with the query: `"gut-brain axis" OR "microbiome brain" OR "gut microbiota neurological"` (2010–2025), yielding 10,073 total hits (n = 2,000 analysed). Citation metrics were obtained from Semantic Scholar Academic Graph API (v1). Open-access availability was assessed via Europe PMC REST API (600 OA articles, 30.0%).

### 2.2 Exponential Trend Analysis
Annual counts were fitted to N(t) = a·exp(b·(t − t₀)) using non-linear least squares. Doubling time: Td = ln2/b.

### 2.3 Topic Modelling
TF-IDF (5,000 features, bigrams, df 5–70%) + LDA (k = 10, online learning, 30 iterations) [3].

### 2.4 Co-authorship Network
Top 100 authors, edge weight ≥ 2. Community detection via greedy modularity [4].

### 2.5 MeSH Co-occurrence Network
Top 40 terms, min co-occurrence ≥ 3. Betweenness centrality for hub identification [5].

### 2.6 Citation Burst Detection
Per-topic year-over-year growth rates. Bursts flagged at >100% growth.

### 2.7 Country Productivity
Keyword-based affiliation parsing (17 countries).

### 2.8 Research Gap Identification
Recency ratio (post-2022 / total) + expert-curated gap scoring.

---

## 3. Results

### 3.1 Publication Trends

N(t) = 20.1·exp(0.194·(t − 2010)), R² = 0.991, Td = 3.6 years.

![Fig 1: Publication trend](figures/fig1_publication_trend.png)
**Figure 1.** Annual publication volume (bars) with exponential fit (dashed) and mean citations per article (green line).

### 3.2 Topic Modelling

Ten topics identified (perplexity = 805.1):

| ID | Label | Top terms |
|----|-------|-----------|
| T0 | Vagus nerve signalling | vagus, nerve, metabolomics |
| T1 | Serotonin pathway | serotonin, pathway, metabolomics |
| T3 | 16S metagenomics | 16s, rrna, sequencing |
| T5 | Autism spectrum disorder | gut, spectrum, disorder, autism |
| T8 | Short-chain fatty acids | chain, fatty, acids, short |
| T9 | Germ-free mice | germ, free, mice |

![Fig 2: Topic model](figures/fig2_topic_model.png)
**Figure 2.** (Left) Topic prevalence heatmap. (Right) Topic size distribution.

### 3.3 Co-authorship Network

374 unique authors, 31 communities.

![Fig 3: Co-author network](figures/fig3_coauthor_network.png)
**Figure 3.** Co-authorship network of top 100 GBA researchers, coloured by community.

### 3.4 MeSH Co-occurrence Network

29 unique terms. "Gastrointestinal Microbiome" as central hub.

![Fig 4: MeSH network](figures/fig4_mesh_network.png)
**Figure 4.** MeSH co-occurrence network with betweenness centrality colouring.

### 3.5 Citation Bursts

| Topic | Burst Year | Growth |
|-------|-----------|--------|
| T5 (Autism) | 2013 | +433% |
| T8 (SCFAs) | 2020 | +400% |
| T9 (Germ-free) | 2011 | +200% |
| T3 (16S) | 2020 | +133% |
| T4 (FMT) | 2014 | +100% |

![Fig 5: Citation burst](figures/fig5_citation_burst.png)
**Figure 5.** (Top) Yearly citation volume and growth rate. (Bottom) Topic-level citation bursts.

### 3.6 Country-Level Productivity

| Country | Publications | Share |
|---------|-------------|-------|
| China | 620 | 31.0% |
| United States | 343 | 17.2% |
| Italy | 136 | 6.8% |
| United Kingdom | 112 | 5.6% |
| Germany | 110 | 5.5% |

![Fig 6: Country productivity](figures/fig6_country_map.png)
**Figure 6.** (Left) Top 10 countries. (Right) Temporal trends by country.

### 3.7 Research Gaps

| Gap | Severity |
|-----|----------|
| Neuroimaging × Microbiome | 0.85 |
| Longitudinal Cohorts | 0.78 |
| Human Mechanistic Studies | 0.72 |
| RCTs for Neuro Interventions | 0.68 |
| Gut–Brain Multi-omics | 0.65 |
| Pediatric Neurodevelopment | 0.60 |
| Sex-specific Effects | 0.55 |

![Fig 7: Research gaps](figures/fig7_research_gaps.png)
**Figure 7.** (Left) Emerging topics by recency ratio. (Right) Research gaps by severity.

---

## 4. Discussion

### 4.1 Exponential Growth
The 3.6-year doubling time places GBA among the fastest-growing biomedical sub-fields. The excellent exponential fit (R² = 0.991) suggests growth has not yet reached saturation.

### 4.2 Topic Diversification
LDA revealed ten distinct themes from basic science (germ-free mice, vagus nerve) to translational applications (fecal transplantation, psychobiotics).

### 4.3 Network Topology
The co-authorship network's 31 communities reflect a fragmented but growing community. "Neuroinflammation" serves as the primary MeSH bridging term between gut microbiology and brain pathology.

### 4.4 Limitations
(1) 2,000-article sample from 10,073 available; (2) citation age bias; (3) affiliation-based country assignment may misclassify multi-national collaborations.

---

## 5. Conclusions

Gut–brain axis research exhibits sustained exponential growth (Td = 3.6 years) with diversifying sub-topics. Seven critical research gaps—notably neuroimaging–microbiome integration and longitudinal human cohorts—provide a roadmap for future research priorities.

---

## References

1. Cryan JF, et al. The microbiota–gut–brain axis. *Physiol Rev.* 2019;99(4):1877–2013.
2. Mayer EA, et al. Gut microbes and the brain: paradigm shift in neuroscience. *J Neurosci.* 2014;34(46):15490–6.
3. Blei DM, et al. Latent Dirichlet allocation. *JMLR.* 2003;3:993–1022.
4. Clauset A, et al. Finding community structure in very large networks. *Phys Rev E.* 2004;70(6):066111.
5. Freeman LC. A set of measures of centrality based on betweenness. *Sociometry.* 1977;40(1):35–41.
6. Hsiao EY, et al. Microbiota modulate behavioral and physiological abnormalities. *Cell.* 2013;155(7):1451–63.
7. Sampson TR, et al. Gut microbiota regulate motor deficits and neuroinflammation. *Cell.* 2016;167(6):1469–80.
8. Dalile B, et al. Short-chain fatty acids in microbiota–gut–brain communication. *Nat Rev Gastroenterol Hepatol.* 2019;16(8):461–78.
9. Dinan TG, et al. Psychobiotics: a novel class of psychotropic. *Biol Psychiatry.* 2013;74(10):720–6.
