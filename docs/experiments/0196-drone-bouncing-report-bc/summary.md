# Experiment 0196 — Learned bouncing-target receiver

- **Status:** complete (positive learned receiver; BC saturates; no benchmark
  freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / learned receiver on a bouncing-target delayed report
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_report_bc.py`
- **CLI:** `python -m fabline drone-bouncing-report-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0079, experiments 0195–0196

## Result in one paragraph

**The bouncing-target receiver is learnable from the 31-feature observation.**
BC reaches **1.00 success / 10.4664 / 343.3 steps / 0.72 final distance**,
slightly fewer steps than the scripted teacher (351.6), with the same score.
Two DAgger rounds add nothing. Stale (0.00), naive (0.00), and no-report
baselines fail. All nine gates pass, including one report and exact replay. BC
saturates; this is a positive baseline, not a challenge. No benchmark freeze.

## Method

- Task config from 0195: target `(98, 50)`, velocity `(0.6, 0)`, no obstacles,
  800 steps, report delay 30.
- Scout index 0 sends one report `(x, y, vx, vy, send_tick)`.
- Receiver observation: 31 features = own 8 with target offsets zeroed + 16
  rays + role/report flag + report position + elapsed/max_steps + reported
  velocity / thrust max.
- Teacher: scripted `BouncingLeadPolicy` with reported-velocity prediction,
  reflected bounds, normalized velocity feedforward, and `kp=1.0`.
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 20 teacher episodes (seeds 31000–31019); 2 DAgger rounds ×20
  (seeds 32000–32019, 33000–33019).
- Evaluation: seeds 110150–110169; teacher, BC, DAgger, stale, and naive.
- Replay: actions + report metadata reproduce the joint state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| teacher | 10.4666 | 1.00 | 0.00 | 351.6 | 0.69 | 1.0 |
| receiver BC | 10.4664 | 1.00 | 0.00 | 343.3 | 0.72 | 1.0 |
| receiver DAgger | 10.4664 | 1.00 | 0.00 | 345.1 | 0.72 | 1.0 |
| stale | 0.4604 | 0.00 | 0.00 | 800.0 | 1.57 | 1.0 |
| naive | 0.3972 | 0.00 | 0.00 | 800.0 | 10.51 | 1.0 |

Rows: 7,264 teacher / 21,560 after two DAgger rounds. Training and evaluation:
27.5 s. Replay: seed 110150, 340 actions, hash
`fa1addfcfd176e4bf9fae1a21049d396690ed1a41514dc50a8ac9c7fe032d9b1`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 BC success | BC ≥0.80 | **pass**, 1.00 |
| H3 DAgger success | DAgger ≥0.80 | **pass**, 1.00 |
| H4 near teacher score | DAgger ≥0.90 × teacher | **pass**, 1.00× |
| H5 stale fails | stale ≤0.20 | **pass**, 0.00 |
| H6 naive fails | naive ≤0.20 | **pass**, 0.00 |
| H7 one report | exactly 1 per reported episode | **pass**, 1.0 |
| H8 replay/hash | exact | **pass** |
| H9 cost | rows/seconds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **The observation contract is sufficient.** Reported velocity + elapsed time
  + own state + rays give the policy everything it needs for the turn.
- **BC saturates.** DAgger adds no measurable gain; the line is a positive
  baseline, not a challenge.
- **BC is slightly faster than the teacher** (343.3 vs 351.6 steps) with the
  same score; the learned policy cuts a little of the intercept.
- **The task is still one speed, one bounce, one delay.** Not a general
  turning-point result.
- **No benchmark freeze.**

## Next

1. Speed sweep is 0197: stale velocity works at 0.2/0.4, fails at 0.6+; lead
   1.00 throughout.
2. A learned receiver at failing speeds or a delay × speed grid.
3. A learned reporter with a report cost.
4. Do not tune MLP size, DAgger budget, observation features, target velocity,
   delay, controller gains, seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-bouncing-report.md`](../../tasks/drone-bouncing-report.md)
- Raw results: `results/drone-bouncing-report-bc/` (ignored)
