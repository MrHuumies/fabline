# Experiment 0178 — Multi-wind generalization on randomized-target search

- **Status:** complete (positive cross-magnitude generalization; diagonal
  direction is a reported challenge; no benchmark freeze)
- **Date:** 2026-12-05
- **Type:** world #2 / robustness generalization diagnostic
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_multiwind_search.py`
- **CLI:** `python -m fabline drone-multiwind-search`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0072, ADR 0073, experiments 0173–0177

## Result in one paragraph

**Multi-wind training generalizes across held-out magnitudes on the training
axis, but not to a held-out diagonal direction.** The wind-aware teacher is
1.00; a single-wind GRU BC trained on `(0.4, 0)` is 0.00 on the held-out winds;
a multi-wind GRU BC trained on ±0.2/±0.4/±0.6 reaches **0.925** (0.85 at
`(0.5, 0)`, 1.00 at `(-0.5, 0)`), and multi-wind DAgger reaches **1.00**. On the
ungated diagonal challenge `(0.3, 0.3)`, multi BC is 0.15 and multi DAgger 0.50.
All seven held-out-magnitude gates pass. No benchmark freeze.

## Method

- Task: randomized target y ~ U(20,80), hidden beyond 30 units.
- Train winds: six x-axis vectors ±0.2, ±0.4, ±0.6; 5 episodes per wind.
- Eval winds: held-out magnitudes `(0.5, 0)`, `(-0.5, 0)`.
- Direction challenge: `(0.3, 0.3)`, reported but not gated.
- Teacher: wind-aware sweep policy.
- Model: fixed-window GRU, 12 steps, hidden 64, 10 epochs, batch 32, Adam,
  learning rate 1e-3.
- Training: single-wind reference 20 episodes; multi-wind BC 30 episodes;
  multi-wind DAgger 2 rounds ×5 per wind.
- Evaluation: seeds 110150–110169, one episode per wind.
- Replay: multi-wind DAgger actions on seed 110150 at `(0.5, 0)` reproduce the
  final state hash.

## Formal results

### Held-out x-axis magnitudes

| Policy | Score | Success | Collision | Steps |
|---|---:|---:|---:|---:|
| wind-aware teacher | 10.3918 | 1.00 | 0.00 | 492.5 |
| single-wind GRU BC | -0.1277 | **0.00** | 0.50 | 1283.2 |
| multi-wind GRU BC | 9.6162 | **0.925** | 0.00 | 628.8 |
| **multi-wind GRU DAgger** | **10.3918** | **1.00** | **0.00** | **508.1** |

Per-wind success:

| Wind | Teacher | Single | Multi | DAgger |
|---|---:|---:|---:|---:|
| `(0.5, 0)` | 1.00 | 0.00 | 0.85 | 1.00 |
| `(-0.5, 0)` | 1.00 | 0.00 | 1.00 | 1.00 |

### Direction challenge (not gated)

| Wind | Teacher | Multi | DAgger |
|---|---:|---:|---:|
| `(0.3, 0.3)` | 1.00 | 0.15 | 0.50 |

Target hidden at reset: **20/20** seeds per eval wind.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 multi BC success | multi BC ≥0.80 | **pass**, 0.925 |
| H3 multi DAgger success | multi DAgger ≥0.90 | **pass**, 1.00 |
| H4 multi beats single | multi BC ≥ single +0.50 | **pass**, +0.925 |
| H5 target hidden at reset | 100% | **pass**, 1.00 |
| H6 replay/hash | exact | **pass** |
| H7 cost | rows/episodes/seconds reported | **pass**, 53,725 DAgger rows / 273.9 s |

`positive = true`; no benchmark freeze.

## Interpretation

- **Cross-magnitude generalization works on the training axis.** Multi-wind
  training beats a single-wind policy by a large margin on held-out magnitudes.
- **DAgger closes the remaining x-axis gap.** Multi-wind BC is 0.925; DAgger is
  1.00.
- **Diagonal direction is a separate challenge.** The model has no diagonal
  training examples; multi BC is 0.15 and DAgger 0.50. This is reported, not
  hidden or tuned.
- **This is not general wind robustness.** One axis, one layout, one model.
- **No benchmark freeze.**

## Next

1. Multi-direction training — 0179: BC mixed (0.60 x-axis, 0.475 diagonal);
   DAgger 1.00 on both.
2. Sensor-bias/dropout robustness next.
3. Keep the diagonal result visible; do not tune it into a win.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-random-search.md`](../../tasks/drone-random-search.md)
- Raw results: `results/drone-multiwind-search/` (ignored)
