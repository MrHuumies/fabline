# RFC 0038 — Latent-confounder robustness for edge recovery

- **Status:** accepted; formal 0111 positive; standard `factory-v0.16`
- **Author:** FABLINE
- **Date:** 2026-11-29
- **Related:** [coverage map](../coverage-map.md),
  [edge recovery task](../tasks/edge-recovery.md),
  [active intervention task](../tasks/active-intervention.md), RFC 0036,
  RFC 0037, ADR 0052, experiment 0111
- **Predecessor:** 0109 edge recovery and 0110 active intervention are positive
  and frozen in `factory-v0.14`/`factory-v0.15`

## Summary

Add an opt-in **latent-confounder robustness** task. Two hidden confounders each
influence three observed nodes. The confounder state is resampled per
intervention, so its children share a strong response correlation without a
direct observed edge. The model must recover the observed direct edges and not
mistake confounded pairs for edges.

This is confounder-robust edge recovery on a known observed node set. It is not
full latent-structure recovery: the hidden confounders are not labeled or
recovered as nodes.

## Why

The 0109/0110 causal graph tasks assume all relevant variables are observed.
A model that equates correlation with causation will treat confounded pairs as
edges. A per-intervention latent state creates exactly that trap while leaving
the observed-edge intervention contrast intact.

The task is a task-layer extension, reuses the 0108/0109 graph and response
models, and does not change the frozen world or the existing tiers.

## Task sketch

- 10 observed nodes; 45 candidate pairs.
- Two hidden confounders, each with three observed children; no direct observed
  edge among the children (preferred).
- Confounder state N(0, 1) per intervention; loadings 0.6–1.0.
- 24 interventions per graph; observed responses = propagation + confounder
  offsets + N(0, 0.05), clipped.
- Label: observed direct edge only; confounded pairs are negative unless a
  direct observed edge also exists.
- Features: standard 0109 pair features (on/off means/max/std, reverse,
  contrasts, sums), which should ignore a per-intervention offset.
- Splits: train families 0/1; validation 2; test 3.

## Baselines

| Baseline | Rule |
|---|---|
| prior | train positive edge rate |
| correlation | abs Pearson correlation across interventions |
| logistic / GBDT / MLP | standard intervention pair features |

The correlation baseline is expected to be fooled by the confounder; the
intervention models are expected to recover observed edges. Model selection
uses validation AUROC.

## Gates

| Gate | Threshold |
|---|---|
| H1 confounder signal | mean correlation on confounded non-edges − ordinary non-edges ≥0.20 |
| H2 latent-robust recovery | selected test AUROC ≥0.75 |
| H3 precision | selected test AP ≥0.60 |
| H4 calibration | selected test ECE ≤0.10 |
| H5 replay | same config reproduces the data digest |
| H6 frozen hash | default world hash unchanged |

If H1/H5/H6 pass and H2–H4 fail, freeze as a challenge; do not lower gates. If
H1 fails, no freeze.

## Non-goals

- Recovering the hidden confounders as nodes or their edges.
- Unknown observed node sets or latent variable discovery.
- Adaptive intervention selection; 0110 owns that axis.
- Changing any frozen benchmark or the existing causal tiers.
- A benchmark version until the formal block is reviewed.
