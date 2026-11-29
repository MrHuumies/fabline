# RFC 0036 — Edge recovery from intervention responses

- **Status:** accepted; formal 0109 positive; standard `factory-v0.14`
- **Author:** FABLINE
- **Date:** 2026-11-29
- **Related:** [coverage map](../coverage-map.md),
  [root-cause task](../tasks/root-cause.md), RFC 0035, ADR 0050,
  experiment 0109
- **Predecessor:** 0108 root-cause diagnosis is positive and frozen in
  `factory-v0.13`; it assumes the graph is known

## Summary

Add an opt-in **edge recovery** task layer. A directed acyclic graph is hidden;
the task samples interventions on individual nodes, propagates the response
through the graph, and observes a noisy all-node response matrix. The model must
predict which directed edges exist. Train and test use different topology
families, so edge recovery is tested on unseen graph structure.

This is direct-edge recovery on a known node set. It is not full causal
discovery with unknown variables, and interventions are sampled, not chosen
adaptively.

## Why

The 0108 root-cause task diagnoses a root on a **known** graph. The remaining
causal gap is learning the graph itself. A limited intervention budget makes
the question causal rather than purely observational: the model sees how each
node responds when another node is intervened on.

The task stays in the task layer, reuses the 0108 topology families, and does
not touch the frozen world or the POMDP/spatial/composition tiers.

## Task sketch

- 10 nodes; 45 candidate directed pairs `(u, v)` with `u < v`.
- Hidden directed acyclic graph from the 0108 families.
- 16 interventions: every node once plus six random repeats; source severity
  1.0; forward propagation with edge transmittance 0.65–0.98.
- Observation per intervention: all-node severity + N(0, 0.05), clipped to
  [0, 1]. The graph is hidden.
- Pair features: response of `v` when `u` is intervened vs not intervened
  (mean/max/std), reverse response, contrasts, and sums.
- Label: 1 if the direct edge `u → v` exists, else 0.
- Splits: train topologies 0/1; validation 2; test 3. Seed ranges are disjoint.

## Baselines

| Baseline | Rule |
|---|---|
| prior | train positive edge rate |
| correlation | intervention contrast `on_mean − off_mean` |
| logistic | logistic regression on pair features |
| GBDT | histogram gradient boosting |
| MLP | 64-unit MLP |

The learned models select on validation AUROC; gates use the selected model on
test. The correlation baseline is scripted and strongly auto-correlated with
direct edges; it is the validity reference.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | correlation test AUROC ≥0.60 |
| H2 learned recovery | selected learned test AUROC ≥0.75 |
| H3 precision | selected learned test AP ≥0.60 |
| H4 calibration | selected learned test ECE ≤0.10 |
| H5 replay | same config reproduces the data digest |
| H6 frozen hash | default world hash unchanged |

If H1/H5/H6 pass and H2/H3/H4 fail, freeze as a challenge; do not lower the
gates. If H1 fails, no freeze.

## Non-goals

- Unknown variables or latent confounders.
- Adaptive intervention selection or active learning.
- Full causal discovery from passive observations only.
- Changing the root-cause, POMDP, spatial, or composition tiers.
- A benchmark version until the formal block is reviewed.
