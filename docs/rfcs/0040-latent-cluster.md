# RFC 0040 — Latent-cluster recovery

- **Status:** accepted; formal 0113 positive; standard `factory-v0.18`
- **Author:** FABLINE
- **Date:** 2026-11-29
- **Related:** [coverage map](../coverage-map.md),
  [latent-edge task](../tasks/latent-edge.md), RFC 0039, ADR 0054,
  experiment 0113
- **Predecessor:** 0112 latent-edge recovery is positive and frozen in
  `factory-v0.17`

## Summary

Add an opt-in **latent-cluster recovery** task. Two disjoint hidden confounders
each influence three observed nodes. The target is the two latent groups:
which observed nodes share a confounder. A pair-level classifier scores
same-cluster pairs; the top-6 edges are decoded into clusters and evaluated
with adjusted Rand index (ARI) and exact group recovery.

This is cluster-level latent-structure recovery. Hidden node identities and a
full latent graph are out of scope.

## Why

The 0112 task recovers pair-level latent edges. This task asks for the latent
groups themselves: a model must identify the 6 confounded nodes and partition
them into two groups of three. Correlation is a strong baseline, but it also
attaches unconfounded nodes to groups; combined intervention+correlation
features should improve the partition.

## Task sketch

- 10 observed nodes; 45 candidate pairs.
- Two disjoint hidden confounders, three observed children each; no direct
  observed edge within a group (preferred).
- Confounder state N(0, 1) per intervention; loadings 0.6–1.0.
- 16 interventions; observed responses = propagation + confounder offsets +
  N(0, 0.05), clipped.
- Label: 1 if the pair is in the same latent group.
- Decoding: top-6 pair scores → union-find components.
- Metrics: ARI over all 10 nodes, exact two-group recovery (ignoring singleton
  attachments), pair AUROC/AP/ECE.
- Splits: train families 0/1; validation 2; test 3.

## Baselines

| Baseline | Rule |
|---|---|
| prior | train positive rate |
| correlation | abs Pearson correlation + top-6 clustering |
| intervention-only | logistic / GBDT / MLP on pair features |
| combined | intervention features + correlation |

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
| H7 replay | same config reproduces the data digest |
| H8 frozen hash | default world hash unchanged |

If H1/H7/H8 pass and H2–H6 fail, freeze as a challenge; do not lower gates. If
H1 fails, no freeze.

## Non-goals

- Hidden node identities or a full latent graph.
- Unknown observed node sets.
- Adaptive intervention selection; 0110 owns that axis.
- Changing any frozen benchmark or the existing causal tiers.
- A benchmark version until the formal block is reviewed.
