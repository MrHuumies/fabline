# Experiment 0193 — Fast moving-target delay regime

- **Status:** preregistered
- **Date:** 2026-12-12
- **Type:** world #2 / moving-target delay sensitivity scope test
- **Task:** `world.drone.moving-report.v1` (fast regime)
- **Code:** `src/fabline/harness/drone_moving_delay_regime.py`
- **CLI:** `python -m fabline drone-moving-delay-regime`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0078, experiments 0190–0192

## Question

Can a faster target with a shorter horizon make report delay matter? The
standard 0190 regime is flat over delays 0–90 because the lead has enough time
to catch up. At target speed 1.8 and 600 steps, the delay should consume the
interception budget.

## Pilot (disclosed)

Target `(62, 50)`, velocity `(1.8, 0)`, `max_steps=600`, seeds
110150–110169:

| Delay | Lead success | Lead steps | Lead final distance | Naive success |
|---:|---:|---:|---:|---:|
| 0 | 1.00 | 417.0 | 0.9 | 0.00 |
| 30 | 0.95 | 426.0 | 1.6 | 0.00 |
| 60 | 0.60 | 490.0 | 6.6 | 0.00 |
| 90 | 0.45 | 518.0 | 8.7 | 0.00 |

The sweep is monotone decreasing. The formal block reuses the standard seeds and
this regime.

## Method

- 2 drones; target `(62, 50)`, velocity `(1.8, 0)`, reflecting at bounds;
  `max_steps=600`.
- Report delay sweep: 0, 30, 60, 90 steps.
- Lead receiver: motion prediction with reflected bounds, velocity feedforward,
  and drag compensation.
- Naive receiver: reported point only.
- Evaluation: seeds 110150–110169, one episode per seed per delay.
- Replay: maximum delay recorded and hashed.

## Gates

| Gate | Threshold |
|---|---|
| H1 delay-0 control | lead at delay 0 ≥0.80 |
| H2 operational delay | lead at delay 30 ≥0.80 |
| H3 delay degradation | lead at delay 90 ≤0.60 |
| H4 monotone lead | lead success non-increasing across delays |
| H5 drop | lead(0) − lead(90) ≥0.30 |
| H6 naive | naive ≤0.20 at every delay |
| H7 one report | exactly 1 per episode per delay |
| H8 replay/hash | exact at the maximum delay |
| H9 cost | delays/seeds/steps/reports reported |

## Freeze rule

- All gates pass: valid delay-sensitivity regime; no automatic benchmark
  freeze.
- H1/H2 fail: the fast regime breaks the lead; report the boundary.
- H3/H5 fail: delay still does not matter; report the null result.
- H4 fails: degradation is non-monotone; report the shape.
- H6–H9 fail: reporting/determinism issue; fix before interpreting.
- Do not tune speed, horizon, delays, controller gains, radius, seeds, or task
  on test.

## Do not

- Freeze a drone benchmark.
- Claim general delay robustness.
- Add stochastic targets, a new path, or a learned receiver here.
- Mix drone and factory scores.
