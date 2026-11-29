# RFC 0035 — Root-cause diagnosis on a fault-propagation graph

- **Status:** accepted; formal 0108 positive; standard `factory-v0.13`
- **Author:** FABLINE
- **Date:** 2026-11-29
- **Related:** [coverage map](../coverage-map.md),
  [causal removal task](../tasks/causal-removal.md), RFC 0033, ADR 0049,
  experiment 0108
- **Predecessor:** task-level counterfactual removal (0079) is positive; no
  graph-recovery task exists

## Summary

Add an opt-in **root-cause diagnosis** task layer. A hidden root node fails on
a seeded directed acyclic fault-propagation graph. The fault propagates forward
with seeded edge transmittance; four leaf sensors report noisy severity. The
model sees the graph, candidate-node descriptors, and sensor values, and must
rank the candidate root nodes. Train and test use different topology families,
so a model that memorizes a fixed graph should fail.

This is the first root-cause/causal slice. It is **not** full edge recovery:
the graph and causal direction are observed; the task tests root attribution
and graph use under topology shift. Edge recovery from interventions is a
separate pre-registration.

## Why

The existing causal task (0079) is task-level: it labels the effect of removing
one of two entities. It does not test whether a model can trace a downstream
symptom back to an upstream cause or use a dependency graph. The coverage map
lists causal graph recovery as an open gap. A small, deterministic propagation
graph fills that gap without touching the frozen world or fault tiers.

## Task sketch

- 10 nodes: 6 candidate roots and 4 leaf sensors.
- Directed acyclic graph, seeded topology family and edge weights.
- One root fails with severity 1.0; severity propagates forward as
  `parent × transmittance`, with transmittance in 0.65–0.98.
- Every candidate has a path to at least one sensor.
- Sensor reading = propagated severity + N(0, 0.05), clipped to [0, 1].
- Observation: candidate descriptors (layer, degree, early flag), sensor
  values, and graph-derived features (reachability, distance, active sensors,
  distance-weighted severity, upstream flags).
- Label: one-hot root candidate.
- Splits: train on topology families 0 and 1; validation family 2; test family
  3 (a held-out random DAG). Seed ranges are disjoint.

## Baselines

| Baseline | Rule |
|---|---|
| prior | most frequent root candidate in train |
| downstream | scripted distance-weighted sensor severity |
| flat GBDT / MLP | candidate descriptors + sensor vector, no graph features |
| graph GBDT / MLP | flat features + reachability/distance/weighted messages |

The flat and graph models use the same classifier class; the comparison is the
feature set, not the model capacity. An end-to-end MPNN is a follow-up.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | downstream ≥ prior +0.10 top-1 |
| H2 graph gain | best graph model ≥ best flat model +0.10 top-1 |
| H3 root-cause | best graph model top-1 ≥0.60 |
| H4 calibration | best graph model ECE ≤0.10 |
| H5 replay | same config reproduces the data digest |
| H6 frozen hash | default world hash unchanged |

If H1/H5/H6 pass and H2/H3/H4 fail, freeze as a challenge; do not lower the
gates. If H1 fails, no freeze.

## Non-goals

- Recovering the edge set from interventions.
- Unknown graphs or hidden causal direction.
- Real factory fault propagation or new world entities.
- Changing the POMDP maintenance, spatial, or composition tiers.
- A benchmark version until the formal block is reviewed.
