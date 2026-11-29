# Benchmark card — factory-v0.16

- **Status:** frozen; causal-latent-confounder tier; **standard**
- **Version:** 0.16.0
- **Package release:** 0.17.0
- **Date:** 2026-11-29
- **World:** task-layer causal graph; default factory world unchanged
- **Plan:** `latent-confounder-v0.16`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-v16 --out results/factory-v0.16`
- **Check:** `python -m fabline benchmark-v16 --out results/factory-v0.16 --check-expected benchmarks/factory-v0.16/expected/summary.json`
- **Predecessor:** `factory-v0.15` and earlier benchmarks remain immutable

## What is frozen

One **latent-confounder robustness** task:

| Task | Kind | Status | Observation | Label |
|---|---|---|---|---|
| latent-confounder | causal / robustness | **standard** | 24 intervention responses on 10 observed nodes, two hidden confounders | 45 candidate observed edges |

Two hidden confounders each influence three observed nodes, with a
per-intervention state. Their children share a strong response correlation
without a direct observed edge. The model must recover the observed direct edges
and not mistake confounded pairs for edges.

## Formal result

Train families 0/1 (80 graphs each, seeds 105000/106000); validation family 2
(40, 107000); test family 3 (80, 109000). 12,600 candidate pairs; positive rate
0.314.

| Model | Val AUROC | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|---:|
| prior | — | 0.500 | 0.335 | 0.665 | 0.021 |
| correlation | — | 0.510 | 0.324 | 0.594 | 0.184 |
| logistic | 0.821 | 0.780 | 0.632 | 0.728 | 0.050 |
| gbdt | **0.837** | **0.800** | **0.681** | **0.749** | **0.091** |
| mlp | 0.835 | 0.801 | 0.672 | 0.739 | 0.058 |

Selected: GBDT.

Gates:

| Gate | Result |
|---|---|
| H1 confounder signal | **pass**, 0.416 |
| H2 latent-robust recovery | **pass**, 0.800 |
| H3 precision | **pass**, AP 0.681 |
| H4 calibration | **pass**, ECE 0.091 |
| H5 replay | pass |
| H6 frozen hash | pass |

## Why standard

All six gates pass. Raw correlation is fooled by the confounder: confounded
non-edges score **0.62** vs **0.20** for ordinary non-edges, and correlation
edge recovery is at chance (AUROC 0.510 / AP 0.324). Intervention features
recover observed edges at AUROC 0.800 / AP 0.681 while the confounded-pair
scores stay near ordinary non-edges.

The GBDT calibration is close to the gate (0.091); the MLP is better calibrated
(0.058) but selected second on validation AUROC. Both are reported.

## Baselines

- Prior: train positive edge rate.
- Correlation: abs Pearson correlation across interventions.
- Logistic / GBDT / MLP: standard 0109 intervention pair features.
- Model selection uses validation AUROC.

## Caveats

- Confounder-robust edge recovery, not latent-structure recovery: the hidden
  confounders are not recovered as nodes or edges.
- Known observed node set; no unknown nodes.
- Fixed 24-intervention sample; adaptive selection is 0110.
- Hand-crafted pair features and standard classifiers, not an end-to-end GNN.
- One held-out topology family; topology diversity is limited.
- GBDT calibration is close to the 0.10 gate.
- The task layer is not canonical world state.

## Changelog

- 2026-11-29 — latent-confounder standard freeze.
