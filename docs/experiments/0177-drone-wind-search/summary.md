# Experiment 0177 — Wind-shift robustness on randomized-target search

- **Status:** complete (positive robustness/OOD diagnostic; no benchmark freeze)
- **Date:** 2026-12-05
- **Type:** world #2 / robustness and OOD diagnostic
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_wind_search.py`
- **CLI:** `python -m fabline drone-wind-search`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0071, ADR 0072, experiments 0173–0176

## Result in one paragraph

**Nominal-trained GRU BC does not transfer to wind, but wind-aware BC and DAgger
recover the task.** Under wind `(0.4, 0)`, the wind-aware teacher is **1.00** and
the uncompensated sweep falls to **0.30**; nominal GRU BC reaches only **0.15**
(score 1.6856). Wind-trained GRU BC reaches **0.85 / 8.8238 / 835.0**, and two
DAgger rounds ×20 recover **1.00 / 10.3918 / 533.0** with zero collisions. The
target is hidden at reset on 20/20 seeds. All seven gates pass, including exact
replay hash. No benchmark freeze.

## Method

- Condition: randomized target y ~ U(20,80), hidden beyond 30 units; constant
  wind `(0.4, 0)`.
- Teacher: wind-aware sweep policy; action minus `wind / thrust_max`.
- Model: fixed-window GRU, 12 steps, hidden 64, 10 epochs, batch 32, Adam,
  learning rate 1e-3.
- Training: nominal GRU BC (wind=0, 20 episodes); wind GRU BC (20 wind-aware
  episodes); wind GRU DAgger (wind BC + 2 rounds ×20 on-policy episodes).
- Evaluation: seeds 110150–110169, one episode each, on wind.
- Replay: wind DAgger actions on seed 110150 reproduce the final state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0385 | 0.00 | 1.00 | 129.8 | 50.95 |
| random | 0.0386 | 0.00 | 1.00 | 131.1 | 50.94 |
| PD (privileged) | 0.0757 | 0.00 | 0.95 | 171.4 | 45.70 |
| wind-aware teacher | 10.3918 | 1.00 | 0.00 | 483.6 | 1.00 |
| uncompensated sweep | 3.3869 | 0.30 | 0.00 | 1848.0 | 1.69 |
| nominal GRU BC | 1.6856 | **0.15** | 0.00 | 2167.1 | 30.15 |
| wind GRU BC | 8.8238 | **0.85** | 0.00 | 835.0 | 10.61 |
| **wind GRU DAgger (2×20)** | **10.3918** | **1.00** | **0.00** | **533.0** | **1.00** |

Target hidden at reset: **20/20** seeds.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 wind teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 nominal BC fails | nominal BC ≤0.20 | **pass**, 0.15 |
| H3 wind BC success | wind BC ≥0.70 | **pass**, 0.85 |
| H4 wind DAgger success | wind DAgger ≥0.90 | **pass**, 1.00 |
| H5 target hidden at reset | 100% | **pass**, 1.00 |
| H6 replay/hash | exact | **pass** |
| H7 cost | rows/episodes/seconds reported | **pass**, 40,183 DAgger rows / 184.1 s |

`positive = true`; no benchmark freeze.

## Interpretation

- **Wind is observable but not automatically used.** The observation includes
  wind components; nominal GRU BC sees them only as zero during training and
  fails when they change.
- **Wind-aware training recovers most of the gap.** Wind GRU BC reaches 0.85.
- **DAgger closes the rest.** Two rounds ×20 recover teacher parity.
- **This is one wind vector on one layout.** It is not a general robustness
  claim; sensor bias/dropout and multi-wind suites are separate.
- **The teacher is wind-aware.** The 0.30 uncompensated result shows that
  ignoring wind is not enough.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. Multi-wind generalization — 0178: held-out x-axis 0.925, diagonal challenge.
2. Multi-direction wind training or sensor-bias/dropout next.
3. True online recurrent policy or multi-agent search.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-random-search.md`](../../tasks/drone-random-search.md)
- Raw results: `results/drone-wind-search/` (ignored)
