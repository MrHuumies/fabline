# Task card — drone bouncing-target delayed report

- **Task ID:** `world.drone.bouncing-report.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0195); learned receiver positive and saturated
  (0196); speed sweep positive (0197); cross-speed learned receiver negative
  (0198); multi-speed training mixed (0199); dense-speed training positive
  (0200); delay × speed grid positive (0201); no benchmark freeze
- **World:** `drone` world #2 (2D point-mass, optional moving targets)
- **Owner:** FABLINE
- **Date:** 2026-12-14
- **RFC:** [`0048-drone-moving-targets.md`](../rfcs/0048-drone-moving-targets.md)
- **ADR:** [`0079-drone-bouncing-report.md`](../decisions/0079-drone-bouncing-report.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

A target starts near the right boundary and moves outward, then bounces and
moves back. By the time the scout sees it, the target is moving left. The scout
includes the target's velocity in its one report. A receiver that uses the
reported velocity predicts the turn and intercepts; a receiver that assumes the
initial velocity predicts the wrong direction and fails.

## Contract

- 2 drones; 100×100 plane; **no obstacles**; dt 0.05; max 800 steps.
- Shared target starts `(98, 50)`, velocity `(0.6, 0)`, reflecting at bounds.
- Scout index 0 sees the target within 30 and sends one report
  `(x, y, vx, vy, send_tick)`.
- Report delivery delay: 30 steps; stale offset 0.9 units.
- Receiver observation: local rays + report payload; the blind has no target
  sensor.
- Controller: thrust-normalized velocity feedforward + drag compensation,
  `kp=1.0`.
- Success: both live drones within the shared target radius.
- Seeds: 110150–110169; one episode per seed.
- Report is task-layer content; target velocity is canonical state.

## Baselines

| Baseline | Rule |
|---|---|
| lead | uses reported velocity and reflected prediction |
| stale | uses initial velocity, wrong after bounce |
| naive | reported point only |
| no report | scripted search without a report |
| receiver BC | MLP cloned from the lead teacher |
| receiver DAgger | MLP trained on two DAgger rounds |

## Results — 0195

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| **lead** | **10.4666** | **1.00** | **0.00** | **351.6** | **0.69** | **1** |
| stale | 0.4604 | 0.00 | 0.00 | 800.0 | 1.57 | 1 |
| naive | 0.3972 | 0.00 | 0.00 | 800.0 | 10.51 | 1 |
| no report | 0.3121 | 0.00 | 0.00 | 800.0 | 22.54 | 0 |

## Gates

| Gate | Threshold | 0195 |
|---|---|---|
| H1 lead success | lead ≥0.80 | pass, 1.00 |
| H2 stale fails | stale ≤0.20 | pass, 0.00 |
| H3 velocity gap | lead ≥ stale +0.50 | pass, +1.00 |
| H4 naive fails | naive ≤0.20 | pass, 0.00 |
| H5 one report | exactly 1 per reported episode | pass, 1.0 |
| H6 targets hidden at reset | 100% | pass, 1.00 |
| H7 target bounces | moving left at end | pass, 1.00 |
| H8 replay/hash | exact | pass |
| H9 cost | seeds/steps/reports reported | pass |

## Results — 0196 (learned receiver)

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| teacher | 10.4666 | 1.00 | 0.00 | 351.6 | 0.69 | 1 |
| receiver BC | 10.4664 | 1.00 | 0.00 | 343.3 | 0.72 | 1 |
| receiver DAgger | 10.4664 | 1.00 | 0.00 | 345.1 | 0.72 | 1 |
| stale | 0.4604 | 0.00 | 0.00 | 800.0 | 1.57 | 1 |
| naive | 0.3972 | 0.00 | 0.00 | 800.0 | 10.51 | 1 |

Rows: 7,264 teacher / 21,560 after two DAgger rounds; 27.5 s.

## Gates — 0196

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | pass, 1.00 |
| H2 BC success | BC ≥0.80 | pass, 1.00 |
| H3 DAgger success | DAgger ≥0.80 | pass, 1.00 |
| H4 near teacher score | DAgger ≥0.90 × teacher | pass, 1.00× |
| H5 stale fails | stale ≤0.20 | pass, 0.00 |
| H6 naive fails | naive ≤0.20 | pass, 0.00 |
| H7 one report | exactly 1 per reported episode | pass, 1.0 |
| H8 replay/hash | exact | pass |
| H9 cost | rows/seconds reported | pass |

BC saturates; this is a positive baseline, not a challenge.

## Speed sweep — 0197

| Speed | Lead | Stale | Naive | No report |
|---:|---:|---:|---:|---:|
| 0.2 | 1.00 | 1.00 | 0.95 | 0.00 |
| 0.4 | 1.00 | 1.00 | 0.00 | 0.00 |
| 0.5 | 1.00 | 0.35 | 0.00 | 0.00 |
| 0.6 | 1.00 | 0.00 | 0.00 | 0.00 |
| 0.8 | 1.00 | 0.00 | 0.00 | 0.35 |
| 1.0 | 1.00 | 0.00 | 0.00 | 0.00 |

The reported velocity becomes necessary above speed 0.5. The no-report 0.35
at speed 0.8 is an accidental crossing by the sweeping blind, not a
communication success.

## Cross-speed learned receiver — 0198

A receiver trained at speed 0.6 generalizes in-distribution (1.00) but not
across speeds: DAgger is 0.00–0.05 at 0.2–0.5 and 0.8–1.0 (cross-speed mean
0.01), while the teacher stays 1.00 at every speed. The velocity feature alone
does not make the learned policy speed-robust.

## Multi-speed learned receiver — 0199

Training on six speeds (0.2/0.4/0.5/0.6/0.8/1.0) gives DAgger 1.00 at all
training speeds and at held-out 0.7/0.9, but **0.00 at held-out 0.3**; cross
mean 0.889, so H4 passes and H3 fails. The 0.3 pocket is a phase/report-timing
failure, not simple interpolation.

## Dense-speed learned receiver — 0200

Training on a 0.1 grid (0.2–1.0) and evaluating on fresh seeds 140150–140169 at
17 speeds closes the pocket: DAgger is **1.00 at every speed** (including
midpoints 0.25–0.95), BC 0.90–1.00, teacher 0.95–1.00. All seven gates pass.

## Delay × speed grid — 0201

Across speeds 0.2–1.0 and delays 0–60, lead is 1.00 in 24/25 cells and 0.85 at
speed 1.0/delay 60. Stale is 1.00 at 0.2/0.4 for all delays and 0.00 at 0.6+.
Naive at speed 0.2 falls 1.00 → 0.70 as delay grows from 0 to 60; from speed 0.4
up it is 0.00.

## Known pitfalls

- **No obstacles.** This isolates the turn; it is not a wall-navigation task.
- **Controller normalization matters.** The task uses a thrust-normalized
  controller with `kp=1.0`; the static potential controller lags.
- **Stale still gets close** (final distance 1.57), but outside the 1.0 radius.
- **The speed boundary is real.** Stale-velocity works at 0.2/0.4, drops to 0.35
  at 0.5, and fails at 0.6+. No-report succeeds 0.35 at 0.8 by accidental
  crossing.
- **The learned receiver is speed-specific.** Training at 0.6 gives 1.00 at 0.6
  but 0.00–0.20 elsewhere; multi-speed training reaches 1.00 at all train speeds
  and 0.7/0.9 but fails at held-out 0.3. Dense 0.1-grid training reaches 1.00 at
  all 17 eval speeds on fresh seeds.
- **Delay mostly does not matter in the grid.** Lead is 1.00 in 24/25 cells;
  only the speed 1.0/delay 60 corner drops to 0.85. Slow naive degrades with
  delay at speed 0.2 (1.00 → 0.70).
- **One bounce, one delay.** Not a general turning-point benchmark.
- **The receiver is scripted in 0195; the learned receiver saturates.** BC 1.00
  and slightly faster than the teacher; DAgger adds nothing.
- **Report velocity is task-layer.** Replay reconstructs it from state/actions.
- Not a benchmark; do not mix with factory scores.
- Do not tune target start/velocity, delay, bounds, controller gains, radius,
  seeds, MLP size, DAgger budget, or task on test.

## Next

1. A phase-aware observation or turning-point sweep.
2. A learned reporter with a report cost.

## Version

`world.drone.bouncing-report.v1` / 0.1.0. Not a frozen benchmark.
