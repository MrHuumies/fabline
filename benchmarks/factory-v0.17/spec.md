# factory-v0.17 benchmark specification

- **Status:** frozen; causal-latent-edge tier; **standard**
- **Version:** 0.17.0
- **Package release:** 0.18.0
- **Date:** 2026-11-29
- **World:** task-layer causal graph; default factory world unchanged
- **Plan:** `latent-edge-v0.17`
- **Runner:** `python -m fabline benchmark-v17`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.16` and earlier benchmarks remain immutable

## Purpose

`factory-v0.17` tests **latent-edge recovery**. Two hidden confounders each
influence three observed nodes with a per-intervention state. A pair sharing a
hidden confounder is a latent edge/path. The model must recover that latent-edge
mask for all observed pairs.

This is pair-level latent-structure recovery. It does not recover hidden node
identities or a full latent graph.

## Contract

- **Graph:** 10 observed nodes; 45 candidate pairs; hidden observed DAG from
  the 0108 families.
- **Latent structure:** two hidden confounders, three observed children each,
  loadings 0.6–1.0, state N(0, 1) per intervention.
- **Interventions:** 24 per graph; every node once plus repeats.
- **Observation:** observed-node severity + confounder offsets + N(0, 0.05),
  clipped to [0, 1]; graph and confounders hidden.
- **Label:** 1 if the pair shares a hidden confounder, else 0.
- **Features:** standard 0109 pair features; combined models add abs
  correlation.
- **Split:** train families 0/1; validation 2; test 3. Seed ranges are disjoint.
- **Metrics:** AUROC, AP, accuracy, balanced accuracy, macro-F1, ECE, Brier.
- **Determinism:** same config reproduces the data digest; default world hash
  unchanged.

## Baselines

| Baseline | Rule |
|---|---|
| prior | train positive rate |
| correlation | abs Pearson correlation across interventions |
| intervention_logistic / gbdt / mlp | pair features only |
| combined_logistic / gbdt / mlp | pair features + correlation |

Model selection uses validation AUROC among the combined models.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | correlation test AUROC ≥0.75 |
| H2 combined gain | selected combined test AUROC ≥ correlation +0.03 |
| H3 latent recovery | selected combined test AUROC ≥0.90 |
| H4 precision | selected combined test AP ≥0.75 |
| H5 calibration | selected combined test ECE ≤0.10 |
| H6 replay | data digest matches |
| H7 frozen hash | default world hash unchanged |

## Expected result

Formal block, 2026-11-29; train 110000/111000, val 112000, test 113000; 80
graphs per train family, 40 val, 80 test; 24 interventions; 12,600 candidate
pairs; positive rate 0.125.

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

| Gate | Result |
|---|---|
| H1 task validity | pass, 0.918 |
| H2 combined gain | pass, +0.057 |
| H3 latent recovery | pass, 0.975 |
| H4 precision | pass, 0.911 |
| H5 calibration | pass, 0.018 |
| H6 replay | pass |
| H7 frozen hash | pass |

Expected-summary check: **0 mismatches**.

## Scope cuts

- Pair-level latent-edge recovery, not hidden node identities or a full latent
  graph.
- Known observed node set; no unknown nodes.
- Fixed 24-intervention sample; adaptive selection is 0110.
- Hand-crafted pair features and standard classifiers, not an end-to-end GNN.
- One held-out topology family; topology diversity is limited.
- No POMDP, spatial, or composition coupling.

## Version history

- 2026-11-29 — latent-edge standard freeze.
