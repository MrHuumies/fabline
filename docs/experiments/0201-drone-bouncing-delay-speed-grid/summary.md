# Experiment 0201 — Bouncing-target delay × speed grid

- **Status:** complete (positive boundary map; no benchmark freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / bouncing-target delay-speed boundary map
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_delay_speed_grid.py`
- **CLI:** `python -m fabline drone-bouncing-delay-speed-grid`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0079, experiments 0197–0200

## Result in one paragraph

**Speed separates the velocity requirement; delay only bites at the corner.**
Across speeds 0.2–1.0 and delays 0–60, lead is **1.00 in 24/25 cells** and
**0.85 at speed 1.0/delay 60** (still above the 0.80 gate). Stale is **1.00 at
speeds 0.2/0.4 for every delay** and **0.00 at 0.6+**. Naive is 1.00 at speed
0.2/delay 0 and 15, 0.95 at 30/45, **0.70 at delay 60**, and 0.00 from speed
0.4 up. All nine gates pass; no benchmark freeze.

## Method

- Bouncing task: target `(98, 50)`, no obstacles, 800 steps, `kp=1.0`.
- Speeds: 0.2, 0.4, 0.6, 0.8, 1.0.
- Delays: 0, 15, 30, 45, 60 steps.
- Lead uses reported velocity; stale uses initial velocity; naive uses reported
  point only.
- Evaluation: seeds 110150–110169, one episode per seed per cell and policy.
- Replay: speed 1.0, delay 60, lead receiver.

## Formal results

| Speed | Delay | Lead | Stale | Naive |
|---:|---:|---:|---:|---:|
| 0.2 | 0 | 1.00 | 1.00 | 1.00 |
| 0.2 | 15 | 1.00 | 1.00 | 1.00 |
| 0.2 | 30 | 1.00 | 1.00 | 0.95 |
| 0.2 | 45 | 1.00 | 1.00 | 0.95 |
| 0.2 | 60 | 1.00 | 1.00 | 0.70 |
| 0.4 | 0 | 1.00 | 1.00 | 0.00 |
| 0.4 | 15 | 1.00 | 1.00 | 0.00 |
| 0.4 | 30 | 1.00 | 1.00 | 0.00 |
| 0.4 | 45 | 1.00 | 1.00 | 0.00 |
| 0.4 | 60 | 1.00 | 1.00 | 0.00 |
| 0.6 | 0 | 1.00 | 0.00 | 0.00 |
| 0.6 | 15 | 1.00 | 0.00 | 0.00 |
| 0.6 | 30 | 1.00 | 0.00 | 0.00 |
| 0.6 | 45 | 1.00 | 0.00 | 0.00 |
| 0.6 | 60 | 1.00 | 0.00 | 0.00 |
| 0.8 | 0 | 1.00 | 0.00 | 0.00 |
| 0.8 | 15 | 1.00 | 0.00 | 0.00 |
| 0.8 | 30 | 1.00 | 0.00 | 0.00 |
| 0.8 | 45 | 1.00 | 0.00 | 0.00 |
| 0.8 | 60 | 1.00 | 0.00 | 0.00 |
| 1.0 | 0 | 1.00 | 0.00 | 0.00 |
| 1.0 | 15 | 1.00 | 0.00 | 0.00 |
| 1.0 | 30 | 1.00 | 0.00 | 0.00 |
| 1.0 | 45 | 1.00 | 0.00 | 0.00 |
| 1.0 | 60 | **0.85** | 0.00 | 0.00 |

Replay: seed 110150, speed 1.0, delay 60, 379 actions, hash
`4bc4cd03cd2047ea3a2d4f3c246db7b84c65a3e0ff10b24dd14a1a9001edc1ef`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 lead all cells | ≥0.80 all 25 | **pass**, min 0.85 |
| H2 slow stale works | ≥0.80 at 0.2/0.4 all delays | **pass**, 1.00 |
| H3 fast stale fails | ≤0.20 at 0.6/0.8/1.0 all delays | **pass**, 0.00 |
| H4 slow naive delay-0 | =1.00 at 0.2/0 | **pass**, 1.00 |
| H5 fast naive fails | ≤0.20 at 0.6/0.8/1.0 all delays | **pass**, 0.00 |
| H6 boundary cell | lead ≥0.80 at 1.0/60 | **pass**, 0.85 |
| H7 one report | exactly 1 per reported episode | **pass** |
| H8 replay/hash | exact at 1.0/60 | **pass** |
| H9 cost | speeds/delays/seeds/reports reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Speed is the main boundary.** Stale works at 0.2/0.4 for all delays and
  fails at 0.6+ regardless of delay.
- **Delay is mostly benign in this grid.** Lead is 1.00 in 24/25 cells; only the
  max-speed/max-delay corner drops to 0.85.
- **Slow naive degrades with delay.** At speed 0.2, naive success falls from 1.00
  at delay 0/15 to 0.95 at 30/45 and 0.70 at 60.
- **One start, one controller.** Not a general delay-speed result.
- **No benchmark freeze.**

## Next

1. Cost-aware report precision is 0202: learned reporter matches oracle net
   8.3665 vs always-state 7.3665; always-position 0.50.
2. A phase-aware observation or turning-point sweep.
3. A noisy reporter or multi-seed/start distribution.
4. Do not tune speeds, delays, start, controller gains, radius, seeds, or task
   on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-bouncing-report.md`](../../tasks/drone-bouncing-report.md)
- Raw results: `results/drone-bouncing-delay-speed-grid/` (ignored)
