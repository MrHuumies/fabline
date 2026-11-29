# Task card — edge recovery from intervention responses

- **Task ID:** `factory.causal.edge-recovery.v1`
- **Version:** 0.1.0
- **Status:** frozen standard in `factory-v0.14` (experiment 0109)
- **World:** task-layer causal graph; default factory world unchanged
- **Owner:** FABLINE
- **Date:** 2026-11-29

## Phenomenon

A directed acyclic graph is hidden. The task samples interventions on
individual nodes, propagates the response forward, and observes a noisy
all-node response matrix. The model must recover which directed edges exist.
Train and test use different topology families, so edge recovery is tested on
unseen graph structure.

## Contract

- **Graph:** 10 nodes; 45 candidate directed pairs `(u, v)` with `u < v`;
  hidden DAG from the 0108 families (layered, chain, branch, random DAG).
- **Interventions:** 16 per graph; every node once plus six random repeats.
- **Propagation:** source severity 1.0; child severity = max(parent ×
  transmittance); transmittance 0.65–0.98.
- **Observation:** all-node severity + N(0, 0.05), clipped to [0, 1]; the graph
  is hidden.
- **Pair features:** response of `v` when `u` is intervened vs not
  (mean/max/std), reverse response, contrasts, and sums.
- **Label:** 1 if the direct edge `u → v` exists.
- **Split:** train topologies 0/1; validation 2; test 3. Seed ranges are
  disjoint.
- **Metrics:** AUROC, average precision, accuracy, balanced accuracy, macro-F1,
  ECE, Brier.
- **Determinism:** same config reproduces the data digest; default world hash
  unchanged.

## Baselines

| Baseline | Rule |
|---|---|
| prior | train positive edge rate |
| correlation | `on_mean − off_mean` intervention contrast |
| logistic / GBDT / MLP | pair-feature classifiers |

Model selection uses validation AUROC; gates use the selected model on test.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | correlation AUROC ≥0.60 |
| H2 learned recovery | selected AUROC ≥0.75 |
| H3 precision | selected AP ≥0.60 |
| H4 calibration | selected ECE ≤0.10 |
| H5 replay | data digest matches |
| H6 frozen hash | default world hash unchanged |

## Known pitfalls

- Direct-edge recovery on a known node set, not full causal discovery with
  latent variables.
- Interventions are sampled, not chosen adaptively.
- The correlation baseline is strong; the learned gain is real but not huge.
- The graph families and intervention budget are design choices, not tuned per
  model.
- The task layer is not canonical world state.
- The default world hash gate is a non-interference check.

## Version

`factory.causal.edge-recovery.v1` / 0.1.0; frozen in `factory-v0.14`.
