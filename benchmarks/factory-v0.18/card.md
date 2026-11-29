# Benchmark card — factory-v0.18

- **Status:** frozen; causal-latent-cluster tier; **standard**
- **Version:** 0.18.0
- **Package release:** 0.19.0
- **Date:** 2026-11-30
- **World:** task-layer causal graph; default factory world unchanged
- **Plan:** `latent-cluster-v0.18`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-v18 --out results/factory-v0.18`
- **Check:** `python -m fabline benchmark-v18 --out results/factory-v0.18 --check-expected benchmarks/factory-v0.18/expected/summary.json`
- **Predecessor:** `factory-v0.17` and earlier benchmarks remain immutable

## What is frozen

One **latent-cluster recovery** task:

| Task | Kind | Status | Observation | Label / metric |
|---|---|---|---|---|
| latent-cluster | causal / clustering | **standard** | 16 intervention responses on 10 observed nodes, two hidden groups | pair same-cluster; ARI + exact groups |

Two disjoint hidden confounders each influence three observed nodes. The target
is the two latent groups. Pair-level same-cluster scores are decoded with
top-6 clustering.

## Formal result

Train families 0/1 (80 graphs each, seeds 120000/121000); validation family 2
(40, 122000); test family 3 (80, 123000). 12,600 candidate pairs; positive rate
0.133.

| Model | Val ARI | Test ARI | Exact | Pair AUROC | Pair AP | Pair ECE |
|---|---:|---:|---:|---:|---:|---:|
| prior | — | 0.000 | 0.000 | 0.500 | 0.133 | 0.000 |
| correlation | — | 0.764 | 0.725 | 0.978 | 0.894 | 0.142 |
| intervention_logistic | 0.264 | 0.258 | 0.013 | 0.678 | 0.240 | 0.014 |
| intervention_gbdt | 0.227 | 0.250 | 0.000 | 0.775 | 0.286 | 0.046 |
| intervention_mlp | 0.264 | 0.287 | 0.013 | 0.708 | 0.262 | 0.016 |
| combined_logistic | 0.676 | 0.834 | 0.800 | 0.987 | 0.940 | 0.019 |
| combined_gbdt | 0.736 | 0.830 | 0.762 | 0.990 | 0.952 | 0.015 |
| combined_mlp | **0.744** | **0.852** | **0.8125** | **0.989** | **0.948** | **0.005** |

Selected: combined MLP.

Gates:

| Gate | Result |
|---|---|
| H1 task validity | **pass**, 0.764 |
| H2 combined gain | **pass**, +0.088 |
| H3 cluster recovery | **pass**, 0.852 |
| H4 exact groups | **pass**, 0.8125 |
| H5 pair precision | **pass**, 0.948 |
| H6 calibration | **pass**, 0.005 |
| H7 replay | pass |
| H8 frozen hash | pass |

## Why standard

All eight gates pass. Correlation finds the groups but attaches stray nodes
(ARI 0.764, exact 0.725, ECE 0.142). Intervention features alone are weak
(0.25–0.29 ARI). Combined MLP reaches 0.852 ARI, 0.8125 exact, and 0.948 pair
AP with ECE 0.005.

## Baselines

- Prior: train positive rate.
- Correlation: abs Pearson correlation + top-6 clustering.
- Intervention-only: logistic / GBDT / MLP on pair features.
- Combined: pair features + correlation.
- Model selection uses validation ARI among combined models.

## Caveats

- Cluster-level latent-structure recovery, not hidden node identities or a full
  latent graph.
- Exact recovery ignores singleton attachments by design; ARI is primary.
- Known observed node set; no unknown nodes.
- Fixed 16-intervention sample; adaptive selection is 0110.
- Hand-crafted pair features and standard classifiers, not an end-to-end GNN.
- One held-out topology family; topology diversity is limited.
- The task layer is not canonical world state.

## Changelog

- 2026-11-30 — latent-cluster standard freeze.
