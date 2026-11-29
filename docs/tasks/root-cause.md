# Task card — root-cause diagnosis on a fault-propagation graph

- **Task ID:** `factory.fault.root-cause.v1`
- **Version:** 0.1.0
- **Status:** frozen standard in `factory-v0.13` (experiment 0108)
- **World:** task-layer graph; default factory world unchanged
- **Owner:** FABLINE
- **Date:** 2026-11-29

## Phenomenon

A hidden root node fails on a directed acyclic fault-propagation graph. The
fault spreads forward with seeded edge transmittance, and four leaf sensors
report noisy severity. Given the graph, candidate-node descriptors, and sensor
values, the agent must rank the candidate root nodes. Train and test use
different topology families, so topology memorization does not transfer.

## Contract

- **Graph:** 10 nodes; 6 candidate roots (indices 0–5), 4 leaf sensors
  (indices 6–9); directed acyclic; every candidate reaches at least one sensor.
- **Topology families:** 0 layered 3-3-4; 1 chain with skip edges; 2 two-hub
  branch; 3 random DAG. Train 0/1, validation 2, test 3.
- **Propagation:** root severity 1.0; child severity = max(parent severity ×
  edge transmittance); transmittance 0.65–0.98.
- **Observation:** candidate layer/degree/early flag, sensor values, and
  graph-derived reachability/distance/active/weighted/upstream features.
- **Label:** one-hot root candidate.
- **Split:** topology-family grouped; train/validation/test seed ranges are
  disjoint.
- **Metrics:** top-1, top-3, MRR, candidate binary accuracy, ECE, Brier.
- **Determinism:** same config reproduces the data digest; default world hash
  unchanged.

## Baselines

| Baseline | Rule |
|---|---|
| prior | most frequent root candidate in train |
| downstream | distance-weighted sensor severity |
| flat_gbdt / flat_mlp | candidate descriptors + sensor vector |
| graph_gbdt / graph_mlp | flat + graph reachability/distance/messages |

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | downstream ≥ prior +0.10 |
| H2 graph gain | graph ≥ flat +0.10 |
| H3 root-cause | graph top-1 ≥0.60 |
| H4 calibration | graph ECE ≤0.10 |
| H5 replay | data digest matches |
| H6 frozen hash | default world hash unchanged |

## Known pitfalls

- This is **root-cause diagnosis**, not full edge recovery. The graph is
  observed; the causal direction is known.
- Graph features are hand-crafted, not an end-to-end GNN.
- The topology families and noise level are design choices, not tuned per
  model.
- The test family is a random DAG; a model can still learn family-specific
  regularities that happen to transfer.
- The task layer is not canonical world state.
- The default world hash gate is a non-interference check, not evidence about
  factory faults.

## Version

`factory.fault.root-cause.v1` / 0.1.0; frozen in `factory-v0.13`.
