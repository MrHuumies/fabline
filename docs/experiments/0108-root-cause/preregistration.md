# Experiment 0108 — Root-cause diagnosis on a fault-propagation graph

- **Status:** complete; standard `factory-v0.13` frozen
- **Date:** 2026-11-29
- **Type:** causal / root-cause diagnosis
- **Task candidate:** `factory.fault.root-cause.v1`
- **Code:** `src/fabline/harness/root_cause.py`
- **CLI:** `python -m fabline root-cause`
- **Benchmark:** [`factory-v0.13`](../../../benchmarks/factory-v0.13/card.md); earlier benchmarks unchanged
- **Related:** RFC 0035, ADR 0049, experiments 0079, 0100

## Question

Can a model use a known fault-propagation graph to trace noisy leaf symptoms
back to a hidden root cause on a **held-out topology**? The existing causal task
(0079) is task-level removal; this task tests root attribution and graph use
under topology shift.

## Hypotheses

- The scripted distance-weighted downstream heuristic beats the train prior.
- Graph-aware features improve root top-1 over the same classifier without
  graph features.
- The best graph model reaches 0.60 top-1 and ECE ≤0.10 on the held-out random
  DAG.
- If graph gain or top-1 fails, the task is a challenge; H3/H4 are not lowered.

## Environment

- 10 nodes: 6 candidates (0–5), 4 leaf sensors (6–9).
- Directed acyclic graph; four topology families:
  - 0: layered 3-3-4;
  - 1: chain with skip edges;
  - 2: two-hub branch;
  - 3: random DAG (held out).
- One hidden root; severity 1.0; child severity = max(parent × transmittance);
  transmittance 0.65–0.98.
- Sensor value = propagated severity + N(0, 0.05), clipped to [0, 1].
- Every candidate has a path to at least one sensor.
- Observation: candidate layer/out-degree/in-degree/early flag, four sensor
  values, and graph reachability/distance/active/weighted/upstream features.
- Label: one-hot root candidate.
- Splits: train families 0/1; validation family 2; test family 3. Seed ranges
  are disjoint.

## Baselines

| Baseline | Rule |
|---|---|
| prior | most frequent root candidate in train |
| downstream | distance-weighted sensor severity |
| flat_gbdt / flat_mlp | candidate descriptors + sensor vector |
| graph_gbdt / graph_mlp | flat + graph features |

The flat and graph models use the same classifier class; the comparison is the
feature set. An end-to-end MPNN is a follow-up, not part of this experiment.

## Seeds and budgets

- Pilot: train 160 per family (seeds 90000/91000), val 80 (92000), test 160
  (94000); same sizes as formal but disjoint seeds. Used for debugging only.
- Formal: train 160 per family (95000/96000), val 80 (97000), test 160 (99000).
- Candidate rows: 3,360; positive rate 1/6.
- GBDT: `HistGradientBoostingClassifier(max_iter=200, random_state=0)`.
- MLP: `MLPClassifier(hidden=(64,), max_iter=500, random_state=0)`.
- Model selection uses validation top-1; gates use the selected model on test.
- Pilot and formal seeds are disjoint.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | downstream test top-1 ≥ prior +0.10 |
| H2 graph gain | selected graph test top-1 ≥ selected flat +0.10 |
| H3 root-cause | selected graph test top-1 ≥0.60 |
| H4 calibration | selected graph test ECE ≤0.10 |
| H5 replay | same config reproduces the data digest |
| H6 frozen hash | default world hash unchanged |

## Freeze rule

- All gates pass: report a standard root-cause task. A new benchmark version is
  a separate decision after review.
- H1/H5/H6 pass but H2/H3/H4 fail: report a challenge; do not lower gates.
- H1 fails: no freeze; the root-cause signal is too weak.
- Do not tune topology families, noise, transmittance, features, classifier
  budgets, or seeds after the formal block.

## Analysis

- Report top-1, top-3, MRR, candidate accuracy, ECE, and Brier for every
  baseline.
- Report the selected graph and flat models, and the validation selection.
- Report the graph gain, scripted gain, and the held-out-topology result.
- Negative or mixed results go first.
- State explicitly that this is root-cause diagnosis, not edge recovery.
