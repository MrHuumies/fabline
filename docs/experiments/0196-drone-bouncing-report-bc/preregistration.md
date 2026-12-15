# Experiment 0196 — Learned bouncing-target receiver

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / learned receiver on a bouncing-target delayed report
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_report_bc.py`
- **CLI:** `python -m fabline drone-bouncing-report-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0079, experiments 0195–0196

## Question

Can a feed-forward receiver learn the turning-point interception from the
reported velocity, elapsed time, own state, and local rays? The scripted lead
solves the task; this experiment tests whether BC is enough.

## Pilot (disclosed)

With 10 teacher episodes, 2 DAgger rounds ×10, MLP 2×64, 300 iterations, and
pilot seeds 120150–120169:

| Policy | Success | Steps | Final distance |
|---|---:|---:|---:|
| BC | 1.00 | 346.8 | 0.78 |
| DAgger round 0 | 1.00 | 365.6 | 0.79 |
| DAgger round 1 | 1.00 | 356.0 | 0.78 |

BC already saturates on the pilot block. The formal block uses 20 teacher
episodes and the standard seeds.

## Method

- Task config from 0195: target `(98, 50)`, velocity `(0.6, 0)`, no obstacles,
  800 steps, report delay 30.
- Scout index 0 sends one report `(x, y, vx, vy, send_tick)`.
- Receiver observation: 31 features = own 8 with target offsets zeroed + 16
  rays + role/report flag + report position + elapsed/max_steps + **reported
  velocity** / thrust max.
- Teacher: scripted `BouncingLeadPolicy` with reported-velocity prediction,
  reflected bounds, normalized velocity feedforward, and `kp=1.0`.
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 20 teacher episodes (seeds 31000–31019); 2 DAgger rounds ×20
  (seeds 32000–32019, 33000–33019).
- Evaluation: seeds 110150–110169; teacher, BC, DAgger, stale, and naive.
- Replay: actions + report metadata reproduce the joint state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 BC success | BC ≥0.80 |
| H3 DAgger success | DAgger ≥0.80 |
| H4 near teacher score | DAgger ≥0.90 × teacher score |
| H5 stale fails | stale ≤0.20 |
| H6 naive fails | naive ≤0.20 |
| H7 one report | exactly 1 per reported episode |
| H8 replay/hash | exact |
| H9 cost | rows/training seconds reported |

## Freeze rule

- All gates pass: positive learned bouncing receiver; no automatic benchmark
  freeze.
- H1 fails: task/teacher regression; stop.
- H2/H3 fail: the observation/controller is not learnable; report the negative
  result and do not tune on test.
- H4 fails: success but poor tracking; report the mixed result.
- H5/H6 fail: baseline unexpected; investigate before interpreting.
- H7–H9 fail: reporting/determinism issue; fix before interpreting.
- Do not tune MLP size, DAgger budget, observation features, target velocity,
  delay, controller gains, seeds, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim a win over the scripted lead or general turning-point results.
- Add a learned reporter, noise, assignment, or collision here.
- Mix drone and factory scores.
