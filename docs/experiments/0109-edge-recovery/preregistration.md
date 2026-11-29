# Experiment 0109 — Edge recovery from intervention responses

- **Status:** complete; standard `factory-v0.14` frozen
- **Date:** 2026-11-29
- **Type:** causal / edge recovery
- **Task candidate:** `factory.causal.edge-recovery.v1`
- **Code:** `src/fabline/harness/edge_recovery.py`
- **CLI:** `python -m fabline edge-recovery`
- **Benchmark:** [`factory-v0.14`](../../../benchmarks/factory-v0.14/card.md); earlier benchmarks unchanged
- **Related:** RFC 0036, ADR 0050, experiments 0079, 0108

## Question

Can a model recover direct edges from a limited intervention budget on a hidden
causal graph, and does it generalize to a held-out topology? The 0108 task
diagnoses a root on a **known** graph; this task learns the graph.

## Hypotheses

- The scripted intervention-contrast correlation recovers edges above chance.
- Learned pairwise models improve AUROC and average precision over correlation.
- The selected learned model reaches AUROC ≥0.75, AP ≥0.60, and ECE ≤0.10 on
  the held-out random DAG.
- If learned recovery or precision fails, the task is a challenge; gates are
  not lowered.

## Environment

- 10 nodes; 45 candidate directed pairs `(u, v)` with `u < v`.
- Hidden DAG from the 0108 topology families:
  - 0 layered 3-3-4;
  - 1 chain with skip edges;
  - 2 two-hub branch;
  - 3 random DAG (held out).
- 16 interventions per graph: every node once plus six random repeats.
- Source severity 1.0; child severity = max(parent × transmittance);
  transmittance 0.65–0.98.
- Observation: all-node severity + N(0, 0.05), clipped to [0, 1]; graph hidden.
- Pair features: on/off mean, max, std; reverse mean; contrasts; sums.
- Label: direct edge present or absent.
- Splits: train families 0/1; validation 2; test 3. Seed ranges are disjoint.

## Baselines

| Baseline | Rule |
|---|---|
| prior | train positive edge rate |
| correlation | `on_mean − off_mean` |
| logistic | logistic regression |
| gbdt | histogram gradient boosting |
| mlp | 64-unit MLP |

Learned models select on validation AUROC; gates use the selected model on test.

## Seeds and budgets

- Pilot: train 80 graphs per family (70000/71000), val 40 (72000), test 80
  (73000). Used for debugging only.
- Formal: train 80 graphs per family (75000/76000), val 40 (77000), test 80
  (79000).
- Candidate pairs: 12,600; positive rate ~0.315.
- Interventions: 16 per graph; noise 0.05.
- Logistic: max_iter 500, random_state 0.
- GBDT: max_iter 200, random_state 0.
- MLP: hidden (64,), max_iter 500, random_state 0.
- Pilot and formal seeds are disjoint.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | correlation test AUROC ≥0.60 |
| H2 learned recovery | selected test AUROC ≥0.75 |
| H3 precision | selected test AP ≥0.60 |
| H4 calibration | selected test ECE ≤0.10 |
| H5 replay | same config reproduces the data digest |
| H6 frozen hash | default world hash unchanged |

## Freeze rule

- All gates pass: report a standard edge-recovery task. A new benchmark version
  is a separate decision after review.
- H1/H5/H6 pass but H2/H3/H4 fail: report a challenge; do not lower gates.
- H1 fails: no freeze; the intervention signal is too weak.
- Do not tune topology families, intervention budget, noise, features,
  classifiers, or seeds after the formal block.

## Analysis

- Report AUROC, AP, accuracy, balanced accuracy, macro-F1, ECE, and Brier for
  every baseline.
- Report the selected learned model and the validation selection.
- Report the learned gain over correlation and the held-out-topology result.
- Negative or mixed results go first.
- State explicitly that this is direct-edge recovery on a known node set, not
  full causal discovery.
