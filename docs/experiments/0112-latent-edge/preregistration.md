# Experiment 0112 — Latent-edge recovery

- **Status:** complete; standard `factory-v0.17` frozen
- **Date:** 2026-11-29
- **Type:** causal / latent structure
- **Task candidate:** `factory.causal.latent-edge.v1`
- **Code:** `src/fabline/harness/latent_edge.py`
- **CLI:** `python -m fabline latent-edge`
- **Benchmark:** [`factory-v0.17`](../../../benchmarks/factory-v0.17/card.md); earlier benchmarks unchanged
- **Related:** RFC 0039, ADR 0053, experiments 0109, 0110, 0111

## Question

Can a model recover which observed pairs share a hidden confounder? The 0111
task asks a model to ignore confounding; this task asks it to recover the
latent edges themselves.

## Hypotheses

- Raw correlation detects latent edges but also fires on direct edges.
- Intervention features alone miss most latent edges.
- A combined model improves AUROC and AP over correlation.
- The selected combined model reaches AUROC ≥0.90, AP ≥0.75, and ECE ≤0.10.
- If combined recovery fails, the task is a challenge; gates are not lowered.

## Environment

- 10 observed nodes; 45 candidate pairs.
- Two hidden confounders, three observed children each; no direct observed edge
  among the children (preferred).
- Confounder state N(0, 1) per intervention; loadings 0.6–1.0.
- 24 interventions; observed responses = propagation + confounder offsets +
  N(0, 0.05), clipped.
- Label: pair shares a hidden confounder.
- Features: standard 0109 pair features; combined model adds abs correlation.
- Splits: train families 0/1; validation 2; test 3.
- Baselines: prior, correlation, intervention-only, combined.
- Model selection: validation AUROC among combined models.

## Seeds and budgets

- Pilot: train 80 graphs per family (100000/101000), val 40 (102000), test 80
  (103000). Used for debugging only.
- Formal: train 80 graphs per family (110000/111000), val 40 (112000), test 80
  (113000).
- Candidate pairs: 12,600; positive rate ~0.125.
- Interventions: 24; noise 0.05.
- Logistic/GBDT/MLP: standard budgets, random_state 0.
- Pilot and formal seeds are disjoint.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | correlation test AUROC ≥0.75 |
| H2 combined gain | selected combined test AUROC ≥ correlation +0.03 |
| H3 latent recovery | selected combined test AUROC ≥0.90 |
| H4 precision | selected combined test AP ≥0.75 |
| H5 calibration | selected combined test ECE ≤0.10 |
| H6 replay | data digest matches |
| H7 frozen hash | default world hash unchanged |

## Freeze rule

- All gates pass: report a standard latent-edge task. A new benchmark version
  is a separate decision after review.
- H1/H6/H7 pass but H2–H5 fail: report a challenge; do not lower gates.
- H1 fails: no freeze; the latent-edge signal is too weak.
- Do not tune the graph families, confounders, loadings, budget, noise,
  features, classifiers, or seeds after the formal block.

## Analysis

- Report AUROC, AP, accuracy, balanced accuracy, macro-F1, ECE, and Brier for
  every baseline.
- Report the combined gain over correlation and the intervention-only result.
- Report the selected combined model and validation selection.
- Negative or mixed results go first.
- State explicitly that this is pair-level latent-edge recovery, not full
  latent-graph recovery.
