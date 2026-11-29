# Task card — latent-cluster recovery

- **Task ID:** `factory.causal.latent-cluster.v1`
- **Version:** 0.1.0
- **Status:** frozen standard in `factory-v0.18` (experiment 0113)
- **World:** task-layer causal graph; default factory world unchanged
- **Owner:** FABLINE
- **Date:** 2026-11-29

## Phenomenon

Two disjoint hidden confounders each influence three observed nodes. The task
is to recover the two latent groups: identify the six confounded nodes and
partition them into two groups of three. Pair-level same-cluster scores are
decoded by taking the top six edges and forming connected components.

This is cluster-level latent-structure recovery. Hidden node identities and a
full latent graph are out of scope.

## Contract

- **Graph:** 10 observed nodes; 45 candidate pairs; hidden observed DAG from
  the 0108 families.
- **Latent structure:** two disjoint hidden confounders, three observed
  children each, loadings 0.6–1.0, state N(0, 1) per intervention.
- **Interventions:** 16 per graph; every node once plus repeats.
- **Observation:** observed-node severity + confounder offsets + N(0, 0.05),
  clipped to [0, 1]; graph and confounders hidden.
- **Label:** 1 if the pair is in the same latent group, else 0.
- **Decoding:** top-6 pair scores → union-find components.
- **Metrics:** adjusted Rand index, exact two-group recovery (ignoring
  singleton attachments), pair AUROC/AP/ECE.
- **Split:** train families 0/1; validation 2; test 3. Seed ranges are disjoint.
- **Determinism:** same config reproduces the data digest; default world hash
  unchanged.

## Baselines

| Baseline | Rule |
|---|---|
| prior | train positive rate |
| correlation | abs Pearson correlation + top-6 clustering |
| intervention_logistic / gbdt / mlp | pair features only |
| combined_logistic / gbdt / mlp | pair features + correlation |

Model selection uses validation ARI among combined models.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | correlation ARI ≥0.50 |
| H2 combined gain | selected ARI ≥ correlation +0.03 |
| H3 cluster recovery | selected ARI ≥0.70 |
| H4 exact groups | selected exact ≥0.55 |
| H5 pair precision | selected pair AP ≥0.80 |
| H6 calibration | selected pair ECE ≤0.10 |
| H7 replay | data digest matches |
| H8 frozen hash | default world hash unchanged |

## Known pitfalls

- Cluster-level latent-structure recovery, not hidden node identities or a full
  latent graph.
- Exact recovery ignores singleton attachments by design; ARI is the primary
  metric.
- Correlation is strong; the combined gain is modest.
- The group sizes, budget, loadings, and noise are design choices, not tuned
  per model.
- The task layer is not canonical world state.

## Version

`factory.causal.latent-cluster.v1` / 0.1.0; frozen in `factory-v0.18`.
