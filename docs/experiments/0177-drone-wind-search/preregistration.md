# Experiment 0177 — Wind-shift robustness on randomized-target search

- **Status:** preregistered
- **Date:** 2026-12-05
- **Type:** world #2 / robustness and OOD diagnostic
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_wind_search.py`
- **CLI:** `python -m fabline drone-wind-search`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0071, ADR 0072, experiments 0173–0176

## Question

Does a nominal-trained GRU BC policy fail under a constant wind shift, and does
wind-aware BC/DAgger recover the scripted search policy?

## Pilot (disclosed)

- Wind `(0.4, 0)`; target hidden at reset 20/20.
- Wind-aware teacher: **10.3918 / 1.00 / 483.6 / 0.00 collisions**.
- Uncompensated sweep: 3.3869 / 0.30.
- Nominal GRU BC on wind: **1.6856 / 0.15**.
- Wind-trained GRU BC: **8.8238 / 0.85**.
- Wind GRU DAgger (2×20): **10.3918 / 1.00 / 533.0**.
- Training: 20 teacher episodes; 10 epochs; 274.0 s total.
- The formal block reuses the 20 standard seeds and is a deterministic
  robustness audit, not a generalization estimate.

## Method

- Task: randomized target y ~ U(20,80), hidden beyond 30 units; constant wind
  `(0.4, 0)`.
- Teacher: wind-aware sweep policy; action minus `wind / thrust_max`.
- Model: fixed-window GRU, 12 steps, hidden 64, 10 epochs, batch 32, Adam,
  learning rate 1e-3.
- Training conditions:
  - nominal GRU BC: wind=0, 20 teacher episodes, evaluated on wind;
  - wind GRU BC: wind=0.4, 20 wind-aware teacher episodes;
  - wind GRU DAgger: wind BC data + 2 rounds ×20 wind on-policy episodes.
- Evaluation: seeds 110150–110169, one episode each, on wind.
- Baselines: hover, random, privileged PD, wind-aware teacher, uncompensated
  sweep, nominal GRU BC, wind GRU BC, wind GRU DAgger.
- Replay: wind DAgger actions on seed 110150 reproduce the final state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 wind teacher success | teacher ≥0.80 |
| H2 nominal BC fails | nominal GRU BC ≤0.20 |
| H3 wind BC success | wind GRU BC ≥0.70 |
| H4 wind DAgger success | wind GRU DAgger ≥0.90 |
| H5 target hidden at reset | 100% of seeds |
| H6 replay/hash | exact |
| H7 cost | rows/episodes/seconds reported |

## Freeze rule

- All gates pass: valid wind robustness diagnostic; no automatic benchmark
  freeze.
- H1 fails: task/teacher issue; stop.
- H2 fails: nominal BC transfers; wind is not a meaningful OOD shift at this
  level.
- H3/H4 fail: wind-aware training/DAgger does not recover; report.
- H5 fails: target visible at reset; adjust layout/beacon.
- H6 fails: determinism/replay issue; stop and fix.
- H7 fails: reporting issue.
- Do not tune wind, episodes, window, hidden size, epochs, DAgger rounds, target
  range, beacon, or sweep path on test.

## Do not

- Freeze a drone benchmark.
- Claim sim-to-real or general robustness from one wind vector.
- Claim recurrence is required; the model is fixed-window.
- Add new layouts, sensors, or multi-agent coverage in this experiment.
