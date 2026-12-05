# Experiment 0178 — Multi-wind generalization on randomized-target search

- **Status:** preregistered
- **Date:** 2026-12-05
- **Type:** world #2 / robustness generalization diagnostic
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_multiwind_search.py`
- **CLI:** `python -m fabline drone-multiwind-search`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0072, ADR 0073, experiments 0173–0177

## Question

Does a GRU trained on a set of x-axis wind vectors generalize to held-out wind
magnitudes on the same axis, and what happens on a held-out diagonal direction?

## Pilot (disclosed)

- Train winds: ±0.2, ±0.4, ±0.6 on x; 5 episodes per wind.
- Held-out eval winds: `(0.5, 0)`, `(-0.5, 0)`.
- Direction challenge: `(0.3, 0.3)`.
- Wind-aware teacher: 1.00 on all eval and challenge winds.
- Single-wind GRU BC (trained on `(0.4, 0)`, 20 episodes): **0.00** on both
  held-out x winds.
- Multi-wind GRU BC: **0.925** held-out x success (0.85 at +0.5, 1.00 at -0.5).
- Multi-wind GRU DAgger (2 rounds ×5 per wind): **1.00** held-out x success.
- Diagonal challenge: multi BC 0.15; multi DAgger 0.50. It is reported but
  **not gated** because the diagonal direction is outside the training axis.
- The formal block reuses the 20 standard seeds and is a deterministic
  robustness audit, not a generalization estimate.

## Method

- Task: randomized target y ~ U(20,80), hidden beyond 30 units.
- Train winds: six x-axis vectors ±0.2, ±0.4, ±0.6.
- Eval winds: held-out magnitudes `(0.5, 0)`, `(-0.5, 0)`.
- Direction challenge: `(0.3, 0.3)`, reported separately.
- Teacher: wind-aware sweep policy.
- Model: fixed-window GRU, 12 steps, hidden 64, 10 epochs, batch 32, Adam,
  learning rate 1e-3.
- Training:
  - single-wind reference: `(0.4, 0)`, 20 episodes;
  - multi-wind BC: 5 episodes per train wind (30 total);
  - multi-wind DAgger: 2 rounds ×5 per wind (30 on-policy episodes per round).
- Baseline reference: wind-aware teacher, single-wind GRU BC.
- Replay: multi-wind DAgger actions on seed 110150 at `(0.5, 0)` reproduce the
  final state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 multi BC success | multi-wind BC ≥0.80 |
| H3 multi DAgger success | multi-wind DAgger ≥0.90 |
| H4 multi beats single | multi BC ≥ single BC +0.50 |
| H5 target hidden at reset | 100% of eval seeds |
| H6 replay/hash | exact |
| H7 cost | rows/episodes/seconds reported |

## Freeze rule

- All gates pass: positive cross-magnitude generalization; no automatic
  benchmark freeze.
- H1 fails: task/teacher issue; stop.
- H2/H3 fail: multi-wind training/DAgger does not generalize; report.
- H4 fails: single-wind transfer is strong enough; the multi-wind claim is not
  supported.
- H5 fails: target visible at reset; adjust layout/beacon.
- H6 fails: determinism/replay issue; stop and fix.
- H7 fails: reporting issue.
- Diagonal challenge is reported but not gated; do not tune it into a win.
- Do not tune wind set, episodes, window, hidden size, epochs, DAgger rounds,
  target range, beacon, or sweep path on test.

## Do not

- Freeze a drone benchmark.
- Claim general wind robustness from x-axis winds.
- Hide the diagonal challenge result.
- Add new layouts, sensors, or multi-agent coverage in this experiment.
