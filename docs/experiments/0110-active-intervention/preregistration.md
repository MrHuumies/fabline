# Experiment 0110 — Adaptive intervention selection for edge recovery

- **Status:** complete; standard `factory-v0.15` frozen
- **Date:** 2026-11-29
- **Type:** causal / active intervention selection
- **Task candidate:** `factory.causal.active-intervention.v1`
- **Code:** `src/fabline/harness/active_intervention.py`
- **CLI:** `python -m fabline active-intervention`
- **Benchmark:** [`factory-v0.15`](../../../benchmarks/factory-v0.15/card.md); earlier benchmarks unchanged
- **Related:** RFC 0037, ADR 0051, experiments 0108, 0109

## Question

Can a sequential intervention policy recover more edges than a random subset at
the same budget? The 0109 task uses 16 sampled interventions; this task uses 8
of 10 nodes and makes the selection a decision.

## Hypotheses

- Oracle-degree selection beats random at the same budget.
- At least one active policy beats random by ≥0.03 AUROC.
- The best active policy reaches AUROC ≥0.75, AP ≥0.60, and ECE ≤0.10 on the
  held-out topology.
- If the active gain or recovery fails, the task is a challenge; gates are not
  lowered.

## Environment

- 10 nodes; 45 candidate directed pairs.
- Hidden DAG from the 0108 families: layered, chain, two-hub branch, random DAG
  (held out).
- Budget 8; one intervention per step.
- Source severity 1.0; child severity = max(parent × transmittance);
  transmittance 0.65–0.98.
- Observation: all-node severity + N(0, 0.05), clipped; graph hidden.
- Pair features and edge labels as in 0109.
- Policies: random subset, active-low, active-high, active-var,
  active-uncertainty, oracle-degree.
- Edge model: logistic regression per policy, trained on train graphs and
  evaluated on validation/test.

## Seeds and budgets

- Pilot: train 80 graphs per family (80000/81000), val 40 (82000), test 80
  (83000). Used for debugging only.
- Formal: train 80 graphs per family (85000/86000), val 40 (87000), test 80
  (89000).
- Candidate pairs: 12,600; positive rate ~0.318.
- Budget: 8 interventions; noise 0.05.
- Logistic edge model: max_iter 500, random_state 0.
- Acquisition model: logistic on random-budget train graphs, max_iter 500.
- Pilot and formal seeds are disjoint.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | oracle-degree test AUROC ≥ random +0.05 |
| H2 active gain | best active test AUROC ≥ random +0.03 |
| H3 edge recovery | best active test AUROC ≥0.75 |
| H4 precision | best active test AP ≥0.60 |
| H5 calibration | best active test ECE ≤0.10 |
| H6 replay | all policy digests match |
| H7 frozen hash | default world hash unchanged |

## Freeze rule

- All gates pass: report a standard active-selection task. A new benchmark
  version is a separate decision after review.
- H1/H6/H7 pass but H2–H5 fail: report a challenge; do not lower gates.
- H1 fails: no freeze; the selection signal is too weak.
- Do not tune the graph families, budget, noise, policies, acquisition model,
  edge model, or seeds after the formal block.

## Analysis

- Report AUROC, AP, accuracy, balanced accuracy, macro-F1, ECE, and Brier for
  every policy.
- Report the selected active policy and the validation selection.
- Report source-count histograms to show where each policy intervenes.
- Report the active gain over random and the oracle-degree upper bound.
- Negative or mixed results go first.
- State explicitly that this is active selection on a known node set, not full
  causal discovery.
