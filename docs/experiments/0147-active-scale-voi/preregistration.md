# Experiment 0147 — Value-of-information acquisition at 16 nodes

- **Status:** preregistered
- **Date:** 2026-12-02
- **Type:** causal / learned active design at scale
- **Task:** `factory.causal.active-intervention-16.v1` (diagnostic variant)
- **Code:** `src/fabline/harness/active_scale_voi.py`
- **CLI:** `python -m fabline active-scale-voi`
- **Benchmark:** no change; `factory-v0.15` remains frozen; the 16-node variant is
  not frozen
- **Related:** experiments 0110, 0145 (VOI at 10 nodes), 0146 (16-node baseline)

## Question

Does the value-of-information acquisition policy beat active-low at the 16-node
scale, where active-low gains +0.037 over random and the oracle headroom is
larger than at 10 nodes?

## Pilot (disclosed)

- 40 train graphs per family, 20 validation, 40 test; budget 12.
- Reference edge model on random-policy training responses.
- 10 random source sets per training graph, sizes 1–11; 7,950 state/candidate
  rows; GBDT 200 iterations.
- Pilot test: VOI **0.8070 AUROC / 0.6400 AP**, random 0.7708 / 0.6070,
  active-low 0.8137 / 0.6843, oracle-degree 0.8398 / 0.7250.
- VOI gains +0.0362 over random but trails active-low by 0.0067.

The formal block below is fixed before the post-registration run.

## Method

- Same 16-node task, families, splits, budget 12, noise 0.05 as 0146.
- Reference model: logistic edge model on random-policy training data.
- Training states: 10 random source sets per training graph, sizes 1–11.
- Candidate label: complete sources + candidate to budget with active-low;
  score with the reference model; label is AUROC against the true adjacency.
- Features: state response mean/variance/max/min, padded source flags, step
  fraction, candidate one-hot, candidate response mean/variance/max/min.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0.
- Execution: greedy predicted-VOI selection; no graph access.
- Edge recovery: logistic pair model trained on the VOI policy's train split;
  evaluated on validation/test.
- Baselines: random, active-low, active-var, oracle-degree from 0146.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | oracle-degree ≥ random +0.05 AUROC |
| H2 VOI gain | VOI ≥ random +0.03 AUROC |
| H3 beats active-low | VOI ≥ active-low AUROC (strict) |
| H4 edge recovery | VOI AUROC ≥0.75 |
| H5 precision | VOI AP ≥0.60 |
| H6 calibration | VOI ECE ≤0.10 |
| H7 replay/hash | digest and frozen hash match |
| H8 cost reported | rows, graphs, seconds reported |

## Freeze rule

- H3 passes and H2 passes: positive VOI scale result; no automatic benchmark
  change.
- H3 fails: report a negative/near-tie boundary and close learned acquisition at
  the 16-node scale. Do not tune features, labels, completion policy, or model.
- H2 fails: VOI does not clear random; report negative.
- H4/H5/H6 fail with H3 pass: competitive but unusable.
- H1/H7/H8 fail: contract or reporting issue.
- Do not change the 16-node baseline or `factory-v0.15`.

## Do not

- Use the hidden graph at execution.
- Tune the VOI model or labels on test.
- Lower H3 to call a tie a win.
- Retune 0145/0146.
