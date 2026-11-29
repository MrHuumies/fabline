# Task card — latent-confounder robustness for edge recovery

- **Task ID:** `factory.causal.latent-confounder.v1`
- **Version:** 0.1.0
- **Status:** frozen standard in `factory-v0.16` (experiment 0111)
- **World:** task-layer causal graph; default factory world unchanged
- **Owner:** FABLINE
- **Date:** 2026-11-29

## Phenomenon

A hidden directed acyclic graph has two latent confounders, each influencing
three observed nodes. The confounder state is resampled per intervention, so its
children share a strong response correlation without a direct observed edge. A
model that treats correlation as causation will mistakingly label confounded
pairs as edges. The task is to recover the **observed direct edges** while
ignoring the confounded pairs.

## Contract

- **Graph:** 10 observed nodes; 45 candidate pairs; hidden observed DAG from
  the 0108 families.
- **Latent structure:** two hidden confounders, three observed children each,
  loadings 0.6–1.0, state N(0, 1) per intervention.
- **Interventions:** 24 per graph; every node once plus repeats.
- **Observation:** all observed-node severity + confounder offsets + N(0, 0.05),
  clipped to [0, 1]; graph and confounders hidden.
- **Label:** observed direct edge only; confounded pairs are negative unless a
  direct observed edge also exists.
- **Features:** standard 0109 pair features (on/off means/max/std, reverse,
  contrasts, sums).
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
expected to recover the observed edges. Model selection uses validation AUROC.

## Gates

| Gate | Threshold |
|---|---|
| H1 confounder signal | confounded non-edge correlation − ordinary non-edge correlation ≥0.20 |
| H2 latent-robust recovery | selected AUROC ≥0.75 |
| H3 precision | selected AP ≥0.60 |
| H4 calibration | selected ECE ≤0.10 |
| H5 replay | data digest matches |
| H6 frozen hash | default world hash unchanged |

## Known pitfalls

- Confounder-robust edge recovery on a known observed node set; the hidden
  confounders are not recovered as nodes.
- Correlation is deliberately fooled; do not treat it as a valid edge-recovery
  baseline.
- The confounder count, children, loadings, budget, and noise are design
  choices, not tuned per model.
- The task layer is not canonical world state.
- The default world hash gate is a non-interference check.

## Version

`factory.causal.latent-confounder.v1` / 0.1.0; frozen in `factory-v0.16`.
