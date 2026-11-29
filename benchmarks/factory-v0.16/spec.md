# factory-v0.16 benchmark specification

- **Status:** frozen; causal-latent-confounder tier; **standard**
- **Version:** 0.16.0
- **Package release:** 0.17.0
- **Date:** 2026-11-29
- **World:** task-layer causal graph; default factory world unchanged
- **Plan:** `latent-confounder-v0.16`
- **Runner:** `python -m fabline benchmark-v16`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.15` and earlier benchmarks remain immutable

## Purpose

`factory-v0.16` tests **latent-confounder robustness for edge recovery**. Two
hidden confounders each influence three observed nodes, with a per-intervention
N(0, 1) state. Their children share a strong response correlation without a
direct observed edge. The model must recover the observed direct edges and not
mistake confounded pairs for edges.

This is confounder-robust edge recovery on a known observed node set. It is not
latent-structure recovery: the hidden confounders are not labeled or recovered
as nodes.

## Contract

- **Graph:** 10 observed nodes; 45 candidate pairs; hidden observed DAG from
  the 0108 families.
- **Latent structure:** two hidden confounders, three observed children each,
  loadings 0.6–1.0, state N(0, 1) per intervention.
- **Interventions:** 24 per graph; every node once plus repeats.
- **Observation:** observed-node severity + confounder offsets + N(0, 0.05),
  clipped to [0, 1]; graph and confounders hidden.
- **Label:** observed direct edge only; confounded pairs are negative unless a
  direct observed edge also exists.
- **Features:** standard 0109 intervention pair features.
- **Split:** train families 0/1; validation 2; test 3. Seed ranges are disjoint.
- **Metrics:** AUROC, AP, accuracy, balanced accuracy, macro-F1, ECE, Brier.
- **Determinism:** same config reproduces the data digest; default world hash
  unchanged.

## Baselines

| Baseline | Rule |
|---|---|
| prior | train positive edge rate |
| correlation | abs Pearson correlation across interventions |
| logistic / GBDT / MLP | intervention pair features |

The correlation baseline is expected to be fooled; the intervention models are
expected to recover observed edges. Model selection uses validation AUROC.

## Gates

| Gate | Threshold |
|---|---|
| H1 confounder signal | confounded non-edge correlation − ordinary non-edge correlation ≥0.20 |
| H2 latent-robust recovery | selected test AUROC ≥0.75 |
| H3 precision | selected test AP ≥0.60 |
| H4 calibration | selected test ECE ≤0.10 |
| H5 replay | data digest matches |
| H6 frozen hash | default world hash unchanged |

## Expected result

Formal block, 2026-11-29; train 105000/106000, val 107000, test 109000; 80
graphs per train family, 40 val, 80 test; 24 interventions; 12,600 candidate
pairs.

| Model | Val AUROC | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|---:|
| prior | — | 0.500 | 0.335 | 0.665 | 0.021 |
| correlation | — | 0.510 | 0.324 | 0.594 | 0.184 |
| logistic | 0.821 | 0.780 | 0.632 | 0.728 | 0.050 |
| gbdt | **0.837** | **0.800** | **0.681** | **0.749** | **0.091** |
| mlp | 0.835 | 0.801 | 0.672 | 0.739 | 0.058 |

Selected: GBDT.

| Gate | Result |
|---|---|
| H1 confounder signal | pass, 0.416 |
| H2 latent-robust recovery | pass, 0.800 |
| H3 precision | pass, 0.681 |
| H4 calibration | pass, 0.091 |
| H5 replay | pass |
| H6 frozen hash | pass |

Expected-summary check: **0 mismatches**.

## Scope cuts

- Confounder-robust edge recovery, not latent-structure recovery.
- Known observed node set; no unknown nodes.
- Fixed 24-intervention sample; adaptive selection is 0110.
- Hand-crafted pair features and standard classifiers, not an end-to-end GNN.
- One held-out topology family; topology diversity is limited.
- No POMDP, spatial, or composition coupling.

## Version history

- 2026-11-29 — latent-confounder standard freeze.
