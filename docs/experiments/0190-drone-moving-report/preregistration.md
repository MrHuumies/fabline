# Experiment 0190 — Moving-target delayed report

- **Status:** preregistered
- **Date:** 2026-12-11
- **Type:** world #2 / moving-target delayed communication task audit
- **Task:** `world.drone.moving-report.v1`
- **Code:** `src/fabline/harness/drone_moving_report.py`
- **CLI:** `python -m fabline drone-moving-report`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, RFC 0048, ADR 0077, ADR 0078, experiments 0187–0189

## Question

Can a receiver use a delayed target-position report to intercept a linearly
moving target, while a receiver that ignores target motion fails? This is the
first delayed-report contract where delay actually changes the payload's value.

## Pilot (disclosed)

With target start `(62, 50)`, velocity `(0.8, 0)`, report delay 30 steps,
`max_steps=1200`, seeds 110150–110169:

| Policy | Success | Steps | Final distance |
|---|---:|---:|---:|
| lead (motion model) | 1.00 | 926.0 | 0.96 |
| naive (stale point) | 0.00 | 1200.0 | 15.84 |
| immediate lead (delay 0) | 1.00 | 926.0 | 0.96 |
| no report | 0.00 | 1200.0 | 22.41 |

The pilot first used the static-target potential controller for the scout and
lead; it lagged the moving target and failed. The final controller adds target
velocity feedforward and drag compensation. The naive receiver keeps the static
controller. The formal block reuses the standard seeds and this controller.

## Method

- 2 drones; 100×100 plane; dt 0.05; max 1,200 steps.
- Shared target starts at `(62, 50)` and moves with constant velocity
  `(0.8, 0)` units/s; it stays in bounds through the episode.
- The target position is part of canonical state; target velocities are an
  optional canonical field, omitted for static tasks.
- Scout index 0 sees the target within 30 and reports `(x, y)` once.
- Report delivery is delayed by 30 steps (1.5 s); stale offset is 1.2 units,
  above the 1.0 target radius.
- Lead receiver predicts the current target from the report, send tick, and
  known target velocity, then uses velocity feedforward + drag compensation.
- Naive receiver goes to the reported point and ignores target motion.
- No-report receiver follows the static sweep policy.
- Baselines: lead, naive, immediate lead, no report.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions + report metadata reproduce the joint state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 lead success | lead ≥0.80 |
| H2 delay gap | lead ≥ naive +0.50 |
| H3 naive not trivial | naive ≤0.20 |
| H4 one report | exactly 1 per episode |
| H5 delay positive | report_delay >0 |
| H6 targets hidden at reset | 100% of episodes |
| H7 target moves | target displacement >0 |
| H8 replay/hash | exact |
| H9 cost | seeds/steps/rays/reports reported |

## Freeze rule

- All gates pass: valid moving-target delayed-report task; no automatic
  benchmark freeze.
- H1 fails: lead controller does not intercept; revise the task, not the test.
- H2/H3 fail: naive baseline too strong; the delay/motion is not discriminative.
- H4–H9 fail: channel/reporting/determinism issue; fix before interpreting.
- Do not tune target start, velocity, delay, controller gains, radius, seeds, or
  task on test.

## Do not

- Freeze a drone benchmark.
- Claim general delay, tracking, or communication results.
- Add learning, noise, multi-report, assignment, or collision here.
- Mix drone and factory scores.
