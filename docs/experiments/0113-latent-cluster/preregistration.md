# Experiment 0113 — Latent-cluster recovery

- **Status:** complete; standard `factory-v0.18` frozen
- **Date:** 2026-11-29
- **Type:** causal / latent structure
- **Task candidate:** `factory.causal.latent-cluster.v1`
- **Code:** `src/fabline/harness/latent_cluster.py`
- **CLI:** `python -m fabline latent-cluster`
- **Benchmark:** [`factory-v0.18`](../../../benchmarks/factory-v0.18/card.md); earlier benchmarks unchanged
- **Related:** RFC 0040, ADR 0054, experiments 0111, 0112

## Question

Can a model recover two latent confounder groups — which observed nodes share a
confounder and how they partition into two groups of three? The 0112 task
recovers pair-level latent edges; this task asks for the groups themselves.

## Hypotheses

- Correlation plus top-6 clustering recovers a substantial part of the latent
  partition.
- Combined intervention+correlation features improve ARI and exact recovery.
- The selected combined model reaches ARI ≥0.70, exact ≥0.55, and pair AP
  ≥0.80 on the held-out topology.
- If cluster recovery fails, the task is a challenge; gates are not lowered.

## Environment

- 10 observed nodes; 45 candidate pairs.
- Two disjoint hidden confounders, three observed children each; no direct
  observed edge within a group (preferred).
- Confounder state N(0, 1) per intervention; loadings 0.6–1.0.
- 16 interventions; observed responses = propagation + confounder offsets +
  N(0, 0.05), clipped.
- Label: same latent group.
- Pair features: standard 0109; combined adds abs correlation.
- Decoding: top-6 pair scores → union-find components.
- Metrics: ARI, exact two-group recovery, pair AUROC/AP/ECE.
- Splits: train families 0/1; validation 2; test 3.

## Seeds and budgets

- Pilot: train 80 graphs per family (100000/101000), val 40 (102000), test 80
  (103000). Used for debugging only.
- Formal: train 80 graphs per family (120000/121000), val 40 (122000), test 80
  (123000).
- Candidate pairs: 12,600; positive rate ~0.133.
- Interventions: 16; noise 0.05.
- Logistic/GBDT/MLP: standard budgets, random_state 0.
- Model selection: validation ARI among combined models.
- Pilot and formal seeds are disjoint.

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

## Freeze rule

- All gates pass: report a standard latent-cluster task. A new benchmark
  version is a separate decision after review.
- H1/H7/H8 pass but H2–H6 fail: report a challenge; do not lower gates.
- H1 fails: no freeze; the cluster signal is too weak.
- Do not tune the graph families, groups, budget, noise, features, classifiers,
  decoder, or seeds after the formal block.

## Analysis

- Report ARI, exact recovery, pair AUROC/AP/ECE for every baseline.
- Report the combined gain over correlation and the intervention-only result.
- Report the selected combined model and validation selection.
- Negative or mixed results go first.
- State explicitly that this is cluster-level latent-structure recovery, not
  hidden-node identity recovery.
