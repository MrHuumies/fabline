# Experiment 0144 — Learned acquisition for active intervention

- **Status:** complete (negative; learned-acquisition line closed at this
  representation; no benchmark freeze)
- **Date:** 2026-12-02
- **Type:** causal / learned active design
- **Task:** `factory.causal.active-intervention.v1` (frozen standard `factory-v0.15`)
- **Code:** `src/fabline/harness/active_learned.py`
- **CLI:** `python -m fabline active-learned`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.15` remains frozen
- **Related:** experiment 0110 (active-low standard)

## Result in one paragraph

**Learned acquisition does not beat the active-low heuristic.** A
response-based node scorer reaches test AUROC **0.800** / AP **0.736**,
versus random **0.772** / **0.701**, active-low **0.834** / **0.776**, and
oracle-degree **0.859** / **0.804**. The gain over random is **+0.028**, just
below the +0.03 gate, and it trails active-low by **0.034 AUROC**. H1/H4/H5/H6/
H7/H8 pass; H2 and H3 fail. The learned-acquisition line is closed at this
representation. **No benchmark freeze.**

## Method

- Task unchanged: 10 nodes, budget 8, hidden DAG, noise 0.05, train families
  0/1, validation 2, test 3.
- Node model: 10 random source sets per training graph (sizes 1–8), 16,000
  rows; features are the padded response profile across sources,
  mean/variance/max/min, and source indicators.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0; target
  is true node degree.
- Policy: start from one random source; predict degree from current responses;
  choose the highest predicted candidate; repeat to budget 8. No graph access at
  execution.
- Edge recovery: logistic pair model trained on the learned policy's train
  split; evaluated on validation/test.
- Baselines: random, active-low, active-high, active-var, active-uncertainty,
  oracle-degree.

## Formal results

| Policy | Test AUROC | Test AP | ECE |
|---|---:|---:|---:|
| oracle-degree | **0.859** | **0.804** | 0.026 |
| active-low | **0.834** | **0.776** | 0.041 |
| active-var | 0.814 | 0.737 | 0.075 |
| **learned** | **0.800** | **0.736** | **0.053** |
| random | 0.772 | 0.701 | 0.064 |
| active-high | 0.752 | 0.675 | 0.077 |
| active-uncertainty | 0.749 | 0.648 | 0.074 |

## Gates

| Gate | Result |
|---|---|
| H1 task validity | **pass**, oracle ≥ random +0.05 |
| H2 learned gain | **fail**, +0.028 < +0.03 |
| H3 beats active-low | **fail**, 0.800 < 0.834 |
| H4 edge recovery | **pass**, 0.800 ≥ 0.75 |
| H5 precision | **pass**, AP 0.736 ≥ 0.60 |
| H6 calibration | **pass**, ECE 0.053 ≤ 0.10 |
| H7 replay/hash | pass |
| H8 cost reported | pass, 16,000 rows / 160 graphs / 1.0 s |

`negative = true`; no benchmark freeze.

## Interpretation

- **Active-low remains the strongest policy.** It reaches 0.834 AUROC, 97% of
  the oracle-degree 0.859; the learned degree proxy reaches 0.800, about 96% of
  active-low.
- **The learned policy does not clear the random-gain gate.** +0.028 is below
  +0.03; this is a near-miss, not a positive result.
- **Response-based degree prediction is insufficient.** The node scorer uses
  observed severity profiles, but active-low's upstream-first rule is a better
  acquisition signal on this graph family.
- **No benchmark change.** `factory-v0.15` and its expected summary are
  unchanged.
- **Close the line.** Do not tune features, model, source schedule, or gates on
  test. A value-of-information objective or a different graph family is a new
  pre-registration.

## Next

1. Do not retune 0144 or 0110.
2. A new pre-registration can test a value-of-information acquisition objective,
   a different graph family, or latent-node acquisition.
3. Keep active-low as the frozen standard and learned acquisition as a negative
   boundary.
4. Do not freeze without a separate decision.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/active-learned/` (ignored)
