# factory-v0.13 benchmark specification

- **Status:** frozen; causal-root-cause tier; **standard**
- **Version:** 0.13.0
- **Package release:** 0.14.0
- **Date:** 2026-11-29
- **World:** task-layer fault-propagation graph; default factory world unchanged
- **Plan:** `root-cause-graph-v0.13`
- **Runner:** `python -m fabline benchmark-v13`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.12` and earlier benchmarks remain immutable

## Purpose

`factory-v0.13` tests **root-cause diagnosis on a fault-propagation graph**. A
hidden root node fails; the fault propagates forward through a seeded directed
acyclic graph; four leaf sensors report noisy severity. The model sees the
graph, candidate-node descriptors, and sensor values, and must rank the
candidate root nodes. Train and test use different topology families, so a
model that memorizes a fixed graph does not transfer.

This is **not** full edge recovery. The graph and causal direction are
observed; the task tests root attribution and graph use under topology shift.
Edge recovery from interventions is a separate pre-registration.

## Contract

- **Graph:** 10 nodes; 6 candidate roots (0–5), 4 leaf sensors (6–9); directed
  acyclic; every candidate reaches at least one sensor.
- **Topology families:**
  - 0: layered 3-3-4;
  - 1: chain with skip edges;
  - 2: two-hub branch;
  - 3: random DAG (held out).
- **Propagation:** root severity 1.0; child severity = max(parent ×
  transmittance); transmittance 0.65–0.98.
- **Sensor noise:** N(0, 0.05), clipped to [0, 1].
- **Observation:** candidate layer/out-degree/in-degree/early flag, four sensor
  values, and graph reachability/distance/active/weighted/upstream features.
- **Label:** one-hot root candidate.
- **Split:** train families 0/1; validation family 2; test family 3. Seed ranges
  are disjoint.
- **Metrics:** top-1, top-3, MRR, candidate accuracy, ECE, Brier.
- **Determinism:** same config reproduces the data digest; default world hash
  unchanged.

## Baselines

| Baseline | Rule |
|---|---|
| prior | most frequent root candidate in train |
| downstream | distance-weighted sensor severity |
| flat GBDT / MLP | candidate descriptors + sensor vector |
| graph GBDT / MLP | flat + graph reachability/distance/messages |

The flat and graph models use the same classifier class; the comparison is the
feature set. An end-to-end MPNN is a follow-up.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | downstream test top-1 ≥ prior +0.10 |
| H2 graph gain | selected graph test top-1 ≥ selected flat +0.10 |
| H3 root-cause | selected graph test top-1 ≥0.60 |
| H4 calibration | selected graph test ECE ≤0.10 |
| H5 replay | same config reproduces the data digest |
| H6 frozen hash | default world hash unchanged |

## Expected result

Formal block, 2026-11-29; train 95000/96000, val 97000, test 99000; 160
episodes per train family, 80 val, 160 test.

| Model | Val top-1 | Test top-1 | Test top-3 | Test MRR | Test ECE |
|---|---:|---:|---:|---:|---:|
| prior | — | 0.156 | 0.500 | 0.402 | — |
| downstream | — | 0.319 | 0.775 | 0.571 | — |
| flat_gbdt | 0.237 | 0.294 | 0.719 | 0.547 | 0.079 |
| flat_mlp | 0.225 | 0.275 | 0.700 | 0.521 | 0.033 |
| graph_gbdt | 0.662 | 0.619 | 0.956 | 0.778 | 0.094 |
| graph_mlp | **0.725** | **0.6625** | **0.981** | **0.817** | **0.025** |

Selected: graph MLP, flat GBDT.

| Gate | Result |
|---|---|
| H1 task validity | pass, +0.163 |
| H2 graph gain | pass, +0.369 |
| H3 root-cause | pass, 0.6625 |
| H4 calibration | pass, 0.025 |
| H5 replay | pass |
| H6 frozen hash | pass |

Expected-summary check: **0 mismatches**.

## Scope cuts

- Root-cause diagnosis only; no edge recovery, unknown graph, or hidden causal
  direction.
- Hand-crafted graph features, not an end-to-end GNN.
- One held-out topology family; topology diversity is limited.
- Task-layer graph only; no new factory entities or fault mechanics.
- No POMDP, spatial, or composition coupling.

## Version history

- 2026-11-29 — root-cause graph standard freeze.
