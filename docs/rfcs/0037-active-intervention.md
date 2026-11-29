# RFC 0037 — Adaptive intervention selection for edge recovery

- **Status:** accepted; formal 0110 positive; standard `factory-v0.15`
- **Author:** FABLINE
- **Date:** 2026-11-29
- **Related:** [coverage map](../coverage-map.md),
  [edge recovery task](../tasks/edge-recovery.md), RFC 0036, ADR 0051,
  experiment 0110
- **Predecessor:** 0109 edge recovery is positive and frozen in
  `factory-v0.14`; it uses sampled interventions

## Summary

Add an opt-in **active intervention selection** task. A hidden DAG is
intervened on sequentially under a fixed budget of 8 interventions. The policy
chooses which node to intervene on next from the responses observed so far.
A logistic edge model then recovers direct edges from the selected response
matrix.

This tests whether active selection beats a random subset at the same budget.
It is active selection on a known node set, not full adaptive causal discovery
with latent variables.

## Why

The 0109 edge-recovery task uses 16 sampled interventions. It shows that direct
edges are recoverable, but it does not test whether the intervention budget can
be spent more intelligently. A budget of 8 of 10 nodes makes selection matter:
some nodes reveal more upstream/downstream structure than others.

The task is a task-layer extension, reuses the 0108/0109 graph and response
models, and does not change the frozen world or the existing tiers.

## Task sketch

- 10 nodes; 45 candidate directed pairs.
- Hidden DAG from the 0108 families.
- Budget: 8 interventions; sequential selection.
- Policies:
  - random subset of 8 nodes;
  - active-low: start random, then intervene on the un-intervened node with
    the lowest observed mean response (upstream-first);
  - active-high: highest observed mean response;
  - active-var: highest response variance;
  - active-uncertainty: a logistic acquisition model trained on random-budget
    train graphs chooses the node covering the most uncertain pairs;
  - oracle-degree: true out-degree top 8 (scripted upper bound).
- Observation per intervention: all-node severity + N(0, 0.05), clipped.
- Pair features and edge labels as in 0109.
- Logistic edge model trained per policy on train graphs; test on the held-out
  topology family.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | oracle-degree test AUROC ≥ random +0.05 |
| H2 active gain | best active test AUROC ≥ random +0.03 |
| H3 edge recovery | best active test AUROC ≥0.75 |
| H4 precision | best active test AP ≥0.60 |
| H5 calibration | best active test ECE ≤0.10 |
| H6 replay | same config reproduces all policy digests |
| H7 frozen hash | default world hash unchanged |

If H1/H6/H7 pass and H2–H5 fail, freeze as a challenge; do not lower gates. If
H1 fails, no freeze.

## Non-goals

- Latent variables or unknown node sets.
- Adaptive intervention design with a learned policy over arbitrary graph
  features; active-uncertainty is a simple acquisition baseline.
- Changing the 0109 edge-recovery task or any frozen benchmark.
- A benchmark version until the formal block is reviewed.
