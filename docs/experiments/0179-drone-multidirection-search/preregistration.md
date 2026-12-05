# Experiment 0179 — Multi-direction wind training

- **Status:** preregistered
- **Date:** 2026-12-05
- **Type:** world #2 / robustness generalization method
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_multiwind_search.py`
- **CLI:** `python -m fabline drone-multiwind-search`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0072, ADR 0073, experiments 0177–0178

## Question

Does adding diagonal winds to multi-wind training improve the held-out diagonal
challenge without losing the held-out x-axis generalization, and does DAgger
recover the BC regression?

## Pilot (disclosed)

- Train winds: six x-axis ±0.2/±0.4/±0.6 plus four diagonal ±0.2/±0.4 on
  `(1,1)`; 5 episodes per wind.
- Eval winds: `(0.5, 0)`, `(-0.5, 0)`.
- Direction challenge: `(0.3, 0.3)`, `(-0.3, -0.3)`.
- Teacher: 1.00 on all eval and challenge winds.
- Single-wind GRU BC (0.4 x): 0.00 held-out x-axis.
- Multi-direction GRU BC: **0.60** held-out x-axis; diagonal mean **0.475**
  (0.55 at +0.3, 0.40 at -0.3).
- Multi-direction GRU DAgger (2×5 per wind): **1.00** held-out x-axis and
  **1.00** diagonal mean.
- The pilot shows a BC regression versus x-axis-only multi-wind BC (0.925), but
  DAgger recovers both axes. The formal block reuses the 20 standard seeds and
  is a deterministic method audit, not a generalization estimate.

## Method

- Task: randomized target y ~ U(20,80), hidden beyond 30 units.
- Train winds: 10 vectors (six x-axis + four diagonal).
- Eval winds: held-out x-axis magnitudes `(0.5, 0)`, `(-0.5, 0)`.
- Direction challenge: `(0.3, 0.3)`, `(-0.3, -0.3)`.
- Teacher: wind-aware sweep policy.
- Model: fixed-window GRU, 12 steps, hidden 64, 10 epochs, batch 32, Adam,
  learning rate 1e-3.
- Training: multi-direction BC 5 episodes per wind (50); multi-direction DAgger
  2 rounds ×5 per wind (100 on-policy episodes total).
- Single-wind reference: `(0.4, 0)`, 20 episodes.
- Replay: DAgger actions on seed 110150 at `(0.5, 0)` reproduce the final state
  hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher x-axis | teacher ≥0.80 |
| H2 multi BC x-axis | multi BC ≥0.50 |
| H3 multi DAgger x-axis | multi DAgger ≥0.90 |
| H4 multi beats single | multi BC ≥ single +0.50 |
| H5 target hidden at reset | 100% of eval seeds |
| H6 replay/hash | exact |
| H7 cost | rows/episodes/seconds reported |
| H8 challenge teacher | challenge teacher ≥0.80 |
| H9 challenge DAgger | challenge DAgger ≥0.90 |
| H10 challenge DAgger gain | challenge DAgger ≥ challenge BC +0.30 |

## Freeze rule

- All gates pass: positive multi-direction DAgger result; no automatic benchmark
  freeze.
- H1/H8 fail: task/teacher issue; stop.
- H2 fails: multi-direction BC below the 0.50 floor; report.
- H3/H4 fail: x-axis DAgger does not recover; report.
- H9/H10 fail: diagonal DAgger does not recover; report.
- H5 fails: target visible at reset; adjust layout/beacon.
- H6 fails: determinism/replay issue; stop and fix.
- H7 fails: reporting issue.
- Report the BC regression versus 0178 explicitly; do not hide it.
- Do not tune wind set, episodes, window, hidden size, epochs, DAgger rounds,
  target range, beacon, or sweep path on test.

## Do not

- Freeze a drone benchmark.
- Claim general wind robustness from one axis plus one diagonal family.
- Promote BC as a win; the BC result is mixed.
- Add new layouts, sensors, or multi-agent coverage in this experiment.
