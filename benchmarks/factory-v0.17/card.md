# Benchmark card — factory-v0.17

- **Status:** frozen; causal-latent-edge tier; **standard**
- **Version:** 0.17.0
- **Package release:** 0.18.0
- **Date:** 2026-11-29
- **World:** task-layer causal graph; default factory world unchanged
- **Plan:** `latent-edge-v0.17`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-v17 --out results/factory-v0.17`
- **Check:** `python -m fabline benchmark-v17 --out results/factory-v0.17 --check-expected benchmarks/factory-v0.17/expected/summary.json`
- **Predecessor:** `factory-v0.16` and earlier benchmarks remain immutable

## What is frozen

One **latent-edge recovery** task:

| Task | Kind | Status | Observation | Label |
|---|---|---|---|---|
| latent-edge | causal / latent structure | **standard** | 24 intervention responses on 10 observed nodes, two hidden confounders | 45 pair-level latent-edge labels |

Two hidden confounders each influence three observed nodes, with a
per-intervention state. A pair sharing a hidden confounder is a latent edge or
path. The model must recover that latent-edge mask. Its children also create
false positives for correlation-based direct-edge recovery.

## Formal result

Train families 0/1 (80 graphs each, seeds 110000/111000); validation family 2
(40, 112000); test family 3 (80, 113000). 12,600 candidate pairs; positive rate
0.125.

| Model | Val AUROC | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|---:|
| prior | — | 0.500 | 0.124 | 0.876 | 0.003 |
| correlation | — | 0.918 | 0.680 | 0.893 | 0.113 |
| intervention_logistic | 0.771 | 0.756 | 0.340 | 0.880 | 0.018 |
| intervention_gbdt | 0.873 | 0.875 | 0.431 | 0.876 | 0.038 |
| intervention_mlp | 0.811 | 0.822 | 0.440 | 0.888 | 0.010 |
| combined_logistic | 0.934 | 0.956 | 0.845 | 0.946 | 0.011 |
| combined_gbdt | **0.963** | **0.975** | **0.911** | **0.963** | **0.018** |
| combined_mlp | 0.944 | 0.967 | 0.895 | 0.959 | 0.007 |

Selected: combined GBDT.

Gates:

| Gate | Result |
|---|---|
| H1 task validity | **pass**, correlation 0.918 |
| H2 combined gain | **pass**, +0.057 over correlation |
| H3 latent recovery | **pass**, 0.975 |
| H4 precision | **pass**, AP 0.911 |
| H5 calibration | **pass**, ECE 0.018 |
| H6 replay | pass |
| H7 frozen hash | pass |

## Why standard

All seven gates pass. Correlation detects latent pairs but is imprecise (AP
0.680); intervention features alone miss most latent edges (AP 0.431). Adding
correlation to the intervention features raises AP to 0.911 and AUROC to 0.975.
The combined GBDT is calibrated (ECE 0.018) and clears the 0.90/0.75 gates.

## Baselines

- Prior: train positive rate.
- Correlation: abs Pearson correlation across interventions.
- Intervention-only: logistic / GBDT / MLP on pair features.
- Combined: pair features + correlation.
- Model selection uses validation AUROC among combined models.

## Caveats

- Pair-level latent-edge recovery, not hidden node identities or a full latent
  graph.
- Known observed node set; no unknown nodes.
- Fixed 24-intervention sample; adaptive selection is 0110.
- Hand-crafted pair features and standard classifiers, not an end-to-end GNN.
- One held-out topology family; topology diversity is limited.
- The task layer is not canonical world state.

## Changelog

- 2026-11-29 — latent-edge standard freeze.
