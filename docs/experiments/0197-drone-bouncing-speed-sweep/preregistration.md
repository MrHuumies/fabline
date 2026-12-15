# Experiment 0197 — Bouncing-target speed sweep

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / bouncing-target speed boundary analysis
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_speed_sweep.py`
- **CLI:** `python -m fabline drone-bouncing-speed-sweep`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0079, experiments 0195–0196

## Question

At what target speed does the reported velocity become necessary? The 0195
bouncing task uses speed 0.6. This sweep tests speeds 0.2, 0.4, 0.5, 0.6, 0.8,
and 1.0 with the same start, delay, and controller.

## Pilot (disclosed)

On seeds 110150–110169:

| Speed | Lead | Stale | Naive | No report |
|---:|---:|---:|---:|---:|
| 0.2 | 1.00 | 1.00 | 0.95 | 0.00 |
| 0.4 | 1.00 | 1.00 | 0.00 | 0.00 |
| 0.5 | 1.00 | 0.35 | 0.00 | 0.00 |
| 0.6 | 1.00 | 0.00 | 0.00 | 0.00 |
| 0.8 | 1.00 | 0.00 | 0.00 | 0.35 |
| 1.0 | 1.00 | 0.00 | 0.00 | 0.00 |

The velocity report becomes necessary between 0.4 and 0.6. The formal block
reuses the standard seeds and these speeds.

## Method

- Bouncing task config: target `(98, 50)`, no obstacles, 800 steps, report delay
  30, `kp=1.0`.
- Target initial velocity `(speed, 0)` for speeds 0.2, 0.4, 0.5, 0.6, 0.8, 1.0.
- Lead uses reported velocity; stale uses initial velocity; naive uses the
  reported point; no-report searches without a report.
- Evaluation: seeds 110150–110169, one episode per seed per speed.
- Replay: maximum speed (1.0) recorded and hashed.

## Gates

| Gate | Threshold |
|---|---|
| H1 lead at all speeds | lead ≥0.80 at every speed |
| H2 slow stale works | stale ≥0.80 at 0.2 and 0.4 |
| H3 fast stale fails | stale ≤0.20 at 0.6, 0.8, 1.0 |
| H4 fast velocity gap | lead ≥ stale +0.50 at 0.6 |
| H5 slow naive works | naive ≥0.80 at 0.2 |
| H6 fast naive fails | naive ≤0.20 at 0.6, 0.8, 1.0 |
| H7 one report | exactly 1 for lead/stale/naive at every speed |
| H8 replay/hash | exact at the maximum speed |
| H9 cost | speeds/seeds/steps/reports reported |

## Freeze rule

- All gates pass: valid speed-boundary characterization; no automatic benchmark
  freeze.
- H1 fails: lead breaks in the speed range; report the boundary.
- H2/H3/H4 fail: velocity report requirement is not where the pilot showed; do
  not tune the sweep after the block.
- H5/H6 fail: naive baseline behaves differently than expected.
- H7–H9 fail: reporting/determinism issue; fix before interpreting.
- Do not tune speeds, start, delay, controller gains, radius, seeds, or task on
  test.

## Do not

- Freeze a drone benchmark.
- Claim general speed robustness.
- Add a learned receiver or reporter, noise, assignment, or collision here.
- Mix drone and factory scores.
