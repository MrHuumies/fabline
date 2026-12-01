# Experiment 0144 — Learned acquisition for active intervention

- **Status:** preregistered
- **Date:** 2026-12-02
- **Type:** causal / learned active design
- **Task:** `factory.causal.active-intervention.v1` (frozen standard `factory-v0.15`)
- **Code:** `src/fabline/harness/active_learned.py`
- **CLI:** `python -m fabline active-learned`
- **Benchmark:** no change; `factory-v0.15` remains frozen
- **Related:** experiment 0110 (active-low standard)

## Question

Can a supervised, response-based acquisition policy beat the active-low
heuristic? Active-low is a strong baseline at AUROC **0.834** vs random
**0.772**; a learned policy must beat both the random gain and the heuristic to
justify replacing it.

## Pilot (disclosed)

- Train families 0/1, 160 graphs; validation family 2; test family 3.
- 10 random source sets per training graph, sizes 1–8; 16,000 node rows.
- Features: padded response profile across sources, mean/variance/max/min,
  source indicators.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0.
- Policy: start from one random source, predict node degree from current
  responses, choose the highest predicted candidate, repeat to budget 8.
- Pilot test: learned AUROC **0.800**, AP 0.736; random 0.772 / 0.701;
  active-low 0.834 / 0.776. The learned gain over random is +0.028, and it does
  not beat active-low.

The formal block below is fixed before the post-registration run.

## Method

- Same task, graph families, splits, seeds, budget 8, noise 0.05 as 0110.
- Node model: response features as in the pilot; HistGradientBoostingRegressor,
  200 iterations, random_state 0.
- Learned policy: greedy predicted-degree selection; no graph access at
  execution.
- Baselines: random, active-low, active-uncertainty, oracle-degree (from the
  existing 0110 generator).
- Edge recovery: logistic pair model trained on the learned policy's train
  split; evaluated on validation and test.
- Replay: regenerate the learned policy data and compare digests; frozen world
  hash unchanged.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | oracle-degree ≥ random + 0.05 AUROC |
| H2 learned gain | learned ≥ random + 0.03 AUROC |
| H3 beats active-low | learned ≥ active-low AUROC |
| H4 edge recovery | learned AUROC ≥ 0.75 |
| H5 precision | learned AP ≥ 0.60 |
| H6 calibration | learned ECE ≤ 0.10 |
| H7 replay/hash | digest and frozen hash match |
| H8 cost reported | rows, graphs, seconds reported |

## Freeze rule

- H3 passes and H2 passes: positive learned-acquisition result; no automatic
  benchmark change.
- H2 or H3 fails: report a negative boundary and close the learned-acquisition
  line at this representation. Do not tune features, model, rollouts, or
  sources.
- H4/H5/H6 fail with H3 pass: method is competitive but not usable; report.
- H1/H7/H8 fail: contract or reporting issue.
- Do not change `factory-v0.15`, its seeds, splits, or expected summary.

## Do not

- Use the hidden graph at execution.
- Tune the learned policy on test.
- Claim the frozen benchmark changed.
- Retune 0110 or its active-low baseline.
