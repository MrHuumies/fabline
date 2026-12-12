# Experiment 0192 — Moving-target delay sweep

- **Status:** preregistered
- **Date:** 2026-12-12
- **Type:** world #2 / moving-target delay sensitivity analysis
- **Task:** `world.drone.moving-report.v1`
- **Code:** `src/fabline/harness/drone_moving_delay_sweep.py`
- **CLI:** `python -m fabline drone-moving-delay-sweep`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0078, experiments 0190–0191

## Question

Does the lead receiver's success degrade as report delay grows, or does exact
motion compensation make the delay irrelevant? The 0190 task uses one 30-step
delay; this sweep tests delays 0, 15, 30, 45, 60, and 90.

## Pilot (disclosed)

On seeds 110150–110169, lead success is 1.00 and naive success is 0.00 at every
delay; lead steps are 926.0 and final distance 0.96 throughout. The sweep is
flat. The formal block reuses the standard seeds and delays.

## Method

- Task config from 0190: target `(62, 50)`, velocity `(0.8, 0)`, 1,200 steps.
- Delays: 0, 15, 30, 45, 60, 90 steps.
- Lead receiver: motion prediction with reflected bounds, velocity feedforward,
  and drag compensation.
- Naive receiver: reported point only.
- Evaluation: seeds 110150–110169, one episode per seed per delay.
- Replay: the maximum delay is recorded and hashed.

## Gates

| Gate | Threshold |
|---|---|
| H1 lead success at every delay | lead ≥0.80 for all delays |
| H2 naive success at every delay | naive ≤0.20 for all delays |
| H3 max-delay lead | lead ≥0.80 at 90 steps |
| H4 one report | exactly 1 per episode per delay |
| H5 replay/hash | exact at the maximum delay |
| H6 cost | delays/seeds/steps/reports reported |

## Freeze rule

- All gates pass: the delay sweep is valid; if flat, report that the task tests
  motion prediction, not delay sensitivity.
- H1 fails: the lead does not tolerate the delay range; report the boundary.
- H2 fails: the naive baseline is too strong at some delay.
- H3–H6 fail: reporting/determinism issue; fix before interpreting.
- Do not tune target velocity/path, delays, controller gains, radius, seeds, or
  task on test.

## Do not

- Freeze a drone benchmark.
- Claim general delay robustness.
- Add a new target path or mechanic here.
- Mix drone and factory scores.
