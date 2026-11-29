# RFC 0039 — Latent-edge recovery

- **Status:** accepted; formal 0112 positive; standard `factory-v0.17`
- **Author:** FABLINE
- **Date:** 2026-11-29
- **Related:** [coverage map](../coverage-map.md),
  [latent-confounder task](../tasks/latent-confounder.md),
  [edge recovery task](../tasks/edge-recovery.md), RFC 0038, ADR 0053,
  experiment 0112
- **Predecessor:** 0111 latent-confounder robustness is positive and frozen in
  `factory-v0.16`

## Summary

Add an opt-in **latent-edge recovery** task. Two hidden confounders each
influence three observed nodes with a per-intervention state. The target is the
**latent-edge mask**: which observed pairs share a hidden confounder. A pair
sharing a confounder is a latent path, not a direct observed edge.

This is latent-structure recovery at the pair level. It does not recover hidden
node identities or a full latent graph.

## Why

The 0111 task asks a model to ignore a confounder when recovering observed
direct edges. This task asks the complementary question: can a model recover
the confounded pairs themselves? Correlation alone finds them but also fires on
direct edges; intervention features alone miss most of them. The combination
should separate latent confounding from direct causation.

## Task sketch

- 10 observed nodes; 45 candidate pairs.
- Two hidden confounders, three observed children each; no direct observed edge
  among the children (preferred).
- Confounder state N(0, 1) per intervention; loadings 0.6–1.0.
- 24 interventions; observed responses = propagation + confounder offsets +
  N(0, 0.05), clipped.
- Label: 1 if the pair shares a hidden confounder, else 0.
- Features: standard 0109 pair features, and a combined model adds the absolute
  response correlation.
- Splits: train families 0/1; validation 2; test 3.

## Baselines

| Baseline | Rule |
|---|---|
| prior | train positive rate |
| correlation | abs Pearson correlation across interventions |
| intervention-only | logistic / GBDT / MLP on pair features |
| combined | intervention features + correlation |

Model selection uses validation AUROC among the combined models.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | correlation test AUROC ≥0.75 |
| H2 combined gain | selected combined test AUROC ≥ correlation +0.03 |
| H3 latent recovery | selected combined test AUROC ≥0.90 |
| H4 precision | selected combined test AP ≥0.75 |
| H5 calibration | selected combined test ECE ≤0.10 |
| H6 replay | same config reproduces the data digest |
| H7 frozen hash | default world hash unchanged |

If H1/H6/H7 pass and H2–H5 fail, freeze as a challenge; do not lower gates. If
H1 fails, no freeze.

## Non-goals

- Recovering hidden node identities or a full latent graph.
- Unknown observed node sets.
- Adaptive intervention selection; 0110 owns that axis.
- Changing any frozen benchmark or the existing causal tiers.
- A benchmark version until the formal block is reviewed.
