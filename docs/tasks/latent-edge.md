# Task card — latent-edge recovery

- **Task ID:** `factory.causal.latent-edge.v1`
- **Version:** 0.1.0
- **Status:** frozen standard in `factory-v0.17` (experiment 0112)
- **World:** task-layer causal graph; default factory world unchanged
- **Owner:** FABLINE
- **Date:** 2026-11-29

## Phenomenon

Two hidden confounders each influence three observed nodes, with a
per-intervention state. A pair sharing a hidden confounder is a **latent edge**
or latent path: it creates a strong response correlation without a direct
observed edge. The task is to recover the latent-edge mask for all observed
pairs.

This complements 0111, which asks the model to ignore confounders when
recovering observed direct edges.

## Contract

- **Graph:** 10 observed nodes; 45 candidate pairs; hidden observed DAG from
  the 0108 families.
- **Latent structure:** two hidden confounders, three observed children each,
  loadings 0.6–1.0, state N(0, 1) per intervention.
- **Interventions:** 24 per graph; every node once plus repeats.
- **Observation:** observed-node severity + confounder offsets + N(0, 0.05),
  clipped to [0, 1]; graph and confounders hidden.
- **Label:** 1 if the pair shares a hidden confounder, else 0.
- **Features:** standard 0109 pair features; the combined model adds the
  absolute response correlation.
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
| H1 task validity | correlation AUROC ≥0.75 |
| H2 combined gain | combined ≥ correlation +0.03 AUROC |
| H3 latent recovery | combined AUROC ≥0.90 |
| H4 precision | combined AP ≥0.75 |
| H5 calibration | combined ECE ≤0.10 |
| H6 replay | data digest matches |
| H7 frozen hash | default world hash unchanged |

## Known pitfalls

- Recovering latent edges at the pair level, not hidden node identities or a
  full latent graph.
- Correlation is strong but imprecise: it fires on direct edges too.
- The confounder count, children, loadings, budget, and noise are design
  choices, not tuned per model.
- The task layer is not canonical world state.
- The default world hash gate is a non-interference check.

## Version

`factory.causal.latent-edge.v1` / 0.1.0; frozen in `factory-v0.17`.
