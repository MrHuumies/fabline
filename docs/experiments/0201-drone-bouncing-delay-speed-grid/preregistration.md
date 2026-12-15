# Experiment 0201 — Bouncing-target delay × speed grid

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / bouncing-target delay-speed boundary map
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_delay_speed_grid.py`
- **CLI:** `python -m fabline drone-bouncing-delay-speed-grid`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0079, experiments 0197–0200

## Question

How do report delay and target speed interact in the bouncing task? The speed
sweep (0197) found the velocity boundary; the delay sweep on the straight target
(0192) was flat. This grid tests speeds 0.2–1.0 at delays 0–60.

## Pilot (disclosed)

On seeds 110150–110169:

| Speed | Lead 0/15/30/45/60 | Stale 0/15/30/45/60 | Naive 0/15/30/45/60 |
|---:|---|---|---|
| 0.2 | 1/1/1/1/1 | 1/1/1/1/1 | 1/1/0.95/0.95/0.70 |
| 0.4 | 1/1/1/1/1 | 1/1/1/1/1 | 0/0/0/0/0 |
| 0.6 | 1/1/1/1/1 | 0/0/0/0/0 | 0/0/0/0/0 |
| 0.8 | 1/1/1/1/1 | 0/0/0/0/0 | 0/0/0/0/0 |
| 1.0 | 1/1/1/1/0.85 | 0/0/0/0/0 | 0/0/0/0/0 |

The grid is mostly separable by speed; delay only bites at speed 1.0/delay 60.
The formal block reuses standard seeds and this grid.

## Method

- Bouncing task config: target `(98, 50)`, no obstacles, 800 steps, `kp=1.0`.
- Speeds: 0.2, 0.4, 0.6, 0.8, 1.0.
- Delays: 0, 15, 30, 45, 60 steps.
- Lead uses reported velocity; stale uses initial velocity; naive uses reported
  point only.
- Evaluation: seeds 110150–110169, one episode per seed per cell and policy.
- Replay: speed 1.0, delay 60, lead receiver.

## Gates

| Gate | Threshold |
|---|---|
| H1 lead all cells | lead ≥0.80 at every speed/delay |
| H2 slow stale works | stale ≥0.80 at speeds 0.2/0.4 and all delays |
| H3 fast stale fails | stale ≤0.20 at speeds 0.6/0.8/1.0 and all delays |
| H4 slow naive delay-0 | naive = 1.00 at speed 0.2, delay 0 |
| H5 fast naive fails | naive ≤0.20 at speeds 0.6/0.8/1.0 and all delays |
| H6 boundary cell | lead ≥0.80 at speed 1.0, delay 60 |
| H7 one report | exactly 1 per reported episode |
| H8 replay/hash | exact at speed 1.0, delay 60 |
| H9 cost | speeds/delays/seeds/reports reported |

## Freeze rule

- All gates pass: valid delay-speed boundary map; no automatic benchmark freeze.
- H1/H6 fail: lead breaks within the grid; report the boundary.
- H2/H3 fail: velocity boundary changes with delay; report the shift.
- H4/H5 fail: naive baseline behaves differently.
- H7–H9 fail: reporting/determinism issue; fix before interpreting.
- Do not tune speeds, delays, start, controller gains, radius, seeds, or task on
  test.

## Do not

- Freeze a drone benchmark.
- Claim general delay/speed robustness.
- Add a learned receiver/reporter, noise, assignment, or collision here.
- Mix drone and factory scores.
