# Experiment 0145 — Value-of-information acquisition

- **Status:** complete (negative/near-tie; VOI line closed at this
  representation; no benchmark freeze)
- **Date:** 2026-12-02
- **Type:** causal / learned active design
- **Task:** `factory.causal.active-intervention.v1` (frozen standard `factory-v0.15`)
- **Code:** `src/fabline/harness/active_voi.py`
- **CLI:** `python -m fabline active-voi`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.15` remains frozen
- **Related:** experiments 0110 (active-low), 0144 (degree proxy negative)

## Result in one paragraph

**The value-of-information policy ties active-low but does not beat it.** VOI
reaches test AUROC **0.8331** / AP **0.7686**, versus active-low **0.8336** /
**0.7757**, random **0.7718** / **0.7006**, and oracle-degree **0.8595** /
**0.8040**. It clears the random-gain gate (+0.061) but fails H3 by **0.0005
AUROC**; H1/H2/H4/H5/H6/H7/H8 pass. The VOI objective recovers the heuristic but
does not improve on it. **No benchmark freeze.**

## Method

- Task unchanged: 10 nodes, budget 8, hidden DAG, noise 0.05, train families
  0/1, validation 2, test 3.
- Reference edge model: logistic model trained on random-policy training
  responses.
- Training states: 10 random source sets per training graph, sizes 1–7; 9,521
  state/candidate rows.
- Candidate label: complete sources + candidate to budget with active-low;
  simulate; score with the reference edge model; label is AUROC against the
  true adjacency.
- Features: state response mean/variance/max/min, padded source flags, step
  fraction, candidate one-hot, candidate response mean/variance/max/min.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0.
- Execution: greedy predicted-VOI selection; no graph access.
- Edge recovery: logistic pair model trained on the VOI policy's train split;
  evaluated on validation/test.

## Formal results

| Policy | Test AUROC | Test AP | ECE |
|---|---:|---:|---:|
| oracle-degree | **0.8595** | **0.8040** | 0.026 |
| active-low | **0.8336** | **0.7757** | 0.041 |
| **VOI** | **0.8331** | **0.7686** | **0.048** |
| active-var | 0.8137 | 0.7375 | 0.075 |
| random | 0.7718 | 0.7006 | 0.064 |
| active-high | 0.7524 | 0.6753 | 0.077 |
| active-uncertainty | 0.7492 | 0.6483 | 0.074 |

## Gates

| Gate | Result |
|---|---|
| H1 task validity | **pass**, oracle ≥ random +0.05 |
| H2 VOI gain | **pass**, +0.061 ≥ +0.03 |
| H3 beats active-low | **fail**, 0.8331 < 0.8336 (−0.0005) |
| H4 edge recovery | **pass**, 0.833 ≥ 0.75 |
| H5 precision | **pass**, AP 0.769 ≥ 0.60 |
| H6 calibration | **pass**, ECE 0.048 ≤ 0.10 |
| H7 replay/hash | pass |
| H8 cost reported | pass, 9,521 rows / 160 graphs / 45.2 s |

`negative = true`; no benchmark freeze.

## Interpretation

- **VOI recovers active-low, but does not beat it.** The AUROC difference is
  −0.0005; AP is −0.0071. This is a practical tie, not a positive replacement.
- **Active-low is still the standard.** It remains 97% of the oracle-degree
  AUROC and better calibrated than VOI.
- **The VOI label is informative but not discriminative.** The model learns the
  heuristic's behavior on this graph family; the remaining gap to oracle-degree
  is not closed by the candidate-ranking objective.
- **No benchmark change.** `factory-v0.15` and its expected summary are
  unchanged.
- **Close the line.** Do not tune features, labels, completion policy, model,
  or gates on test. A different objective or graph family is a new
  pre-registration.

## Next

1. Do not retune 0145 or 0110.
2. A new pre-registration can test a different acquisition objective, a new
   graph family, or latent-node active design.
3. Keep active-low as the frozen standard; 0144/0145 are the learned-design
   boundaries.
4. Do not freeze without a separate decision.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/active-voi/` (ignored)
