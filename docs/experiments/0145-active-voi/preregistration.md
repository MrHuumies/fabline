# Experiment 0145 — Value-of-information acquisition

- **Status:** preregistered
- **Date:** 2026-12-02
- **Type:** causal / learned active design
- **Task:** `factory.causal.active-intervention.v1` (frozen standard `factory-v0.15`)
- **Code:** `src/fabline/harness/active_voi.py`
- **CLI:** `python -m fabline active-voi`
- **Benchmark:** no change; `factory-v0.15` remains frozen
- **Related:** experiments 0110 (active-low), 0144 (degree proxy negative)

## Question

Can a rollout-labeled value-of-information (VOI) acquisition policy beat the
active-low heuristic where the degree proxy did not? The label for a candidate
is the edge-recovery AUROC after adding it and completing the budget with
active-low. The policy never sees the hidden graph at execution.

## Pilot (disclosed)

- Reference edge model: logistic model on random-policy training responses.
- 10 random source sets per training graph, sizes 1–7; 9,521 state/candidate
  rows.
- Voi model: HistGradientBoostingRegressor, 200 iterations, random_state 0.
- Execution: start from one random source; predict the VOI label for each
  candidate; choose the highest; repeat to budget 8.
- Pilot test: VOI AUROC **0.8331**, AP 0.7686; random 0.7718 / 0.7006;
  active-low 0.8336 / 0.7757. The VOI policy ties active-low (-0.0005 AUROC)
  but does not beat it.

The formal block below is fixed before the post-registration run.

## Method

- Same task, graph families, splits, seeds, budget 8, noise 0.05 as 0110.
- Reference model: `_train_acquisition` logistic edge model on random training
  sources.
- Training states: 10 random source sets per training graph, sizes 1–7.
- Candidate label: complete sources + candidate to budget with active-low;
  simulate; fit no new edge model; score with the reference model; label is the
  AUROC against the true adjacency.
- Features: state response mean/variance/max/min, padded source flags, step
  fraction, candidate one-hot, candidate response mean/variance/max/min.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0.
- Execution: greedy predicted-VOI selection; no graph access.
- Edge recovery: logistic pair model trained on the VOI policy's train split;
  evaluated on validation/test.
- Baselines: random, active-low, active-var, active-uncertainty,
  oracle-degree.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | oracle-degree ≥ random + 0.05 AUROC |
| H2 VOI gain | VOI ≥ random + 0.03 AUROC |
| H3 beats active-low | VOI ≥ active-low AUROC (strict) |
| H4 edge recovery | VOI AUROC ≥ 0.75 |
| H5 precision | VOI AP ≥ 0.60 |
| H6 calibration | VOI ECE ≤ 0.10 |
| H7 replay/hash | digest and frozen hash match |
| H8 cost reported | rows, graphs, seconds reported |

## Freeze rule

- H3 passes and H2 passes: positive VOI result; no automatic benchmark change.
- H3 fails: report a negative/tie boundary and close the VOI line at this
  representation. Do not tune features, labels, completion policy, or model.
- H2 fails: VOI does not clear the random baseline; report negative.
- H4/H5/H6 fail with H3 pass: report a competitive but unusable method.
- H1/H7/H8 fail: contract or reporting issue.
- Do not change `factory-v0.15`, its seeds, splits, or expected summary.

## Do not

- Use the hidden graph at execution.
- Tune the VOI model or labels on test.
- Lower H3 to call a tie a win.
- Retune 0110 or 0144.
