# Experiment 0111 — Latent-confounder robustness for edge recovery

- **Status:** complete; standard `factory-v0.16` frozen
- **Date:** 2026-11-29
- **Type:** causal / latent confounding
- **Task candidate:** `factory.causal.latent-confounder.v1`
- **Code:** `src/fabline/harness/latent_confounder.py`
- **CLI:** `python -m fabline latent-confounder`
- **Benchmark:** [`factory-v0.16`](../../../benchmarks/factory-v0.16/card.md); earlier benchmarks unchanged
- **Related:** RFC 0038, ADR 0052, experiments 0109, 0110

## Question

Can intervention-based edge recovery ignore a hidden confounder that creates
strong response correlation between observed nodes? The 0109/0110 tasks assume
all relevant variables are observed; this task adds two latent confounders and
labels only observed direct edges.

## Hypotheses

- Raw correlation is fooled by confounded pairs.
- Intervention pair features recover observed edges without labeling the
  confounded pairs as edges.
- The selected model reaches AUROC ≥0.75, AP ≥0.60, and ECE ≤0.10 on the
  held-out topology.
- If latent-robust recovery fails, the task is a challenge; gates are not
  lowered.

## Environment

- 10 observed nodes; 45 candidate pairs.
- Hidden observed DAG from the 0108 families.
- Two latent confounders, three observed children each; no direct observed edge
  among the children (preferred).
- Confounder state N(0, 1) per intervention; loadings 0.6–1.0.
- 24 interventions per graph; observed response = propagation + confounder
  offsets + N(0, 0.05), clipped.
- Label: observed direct edge only.
- Features: standard 0109 pair features.
- Baselines: prior, raw correlation, logistic, GBDT, MLP.
- Splits: train families 0/1; validation 2; test 3.

## Seeds and budgets

- Pilot: train 80 graphs per family (100000/101000), val 40 (102000), test 80
  (103000). Used for debugging only.
- Formal: train 80 graphs per family (105000/106000), val 40 (107000), test 80
  (109000).
- Candidate pairs: 12,600; positive rate ~0.316.
- Interventions: 24; noise 0.05.
- Logistic/GBDT/MLP: standard budgets, random_state 0.
- Pilot and formal seeds are disjoint.

## Gates

| Gate | Threshold |
|---|---|
| H1 confounder signal | confounded non-edge correlation − ordinary non-edge correlation ≥0.20 |
| H2 latent-robust recovery | selected test AUROC ≥0.75 |
| H3 precision | selected test AP ≥0.60 |
| H4 calibration | selected test ECE ≤0.10 |
| H5 replay | data digest matches |
| H6 frozen hash | default world hash unchanged |

## Freeze rule

- All gates pass: report a standard latent-confounder task. A new benchmark
  version is a separate decision after review.
- H1/H5/H6 pass but H2–H4 fail: report a challenge; do not lower gates.
- H1 fails: no freeze; the confounder signal is too weak.
- Do not tune the graph families, confounders, loadings, budget, noise,
  features, classifiers, or seeds after the formal block.

## Analysis

- Report AUROC, AP, accuracy, balanced accuracy, macro-F1, ECE, and Brier for
  every baseline.
- Report the confounder signal and the confounded non-edge rate.
- Report the selected model and the validation selection.
- Report the correlation failure separately from the intervention models.
- Negative or mixed results go first.
- State explicitly that this is confounder-robust edge recovery, not latent
  variable recovery.
