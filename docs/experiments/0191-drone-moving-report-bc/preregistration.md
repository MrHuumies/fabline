# Experiment 0191 — Learned moving-target receiver

- **Status:** preregistered
- **Date:** 2026-12-12
- **Type:** world #2 / learned receiver on a moving-target delayed report
- **Task:** `world.drone.moving-report.v1`
- **Code:** `src/fabline/harness/drone_moving_report_bc.py`
- **CLI:** `python -m fabline drone-moving-report-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0078, experiments 0189–0190

## Question

Can a feed-forward policy learn the lead receiver's delayed-report interception
from the report, elapsed time, known target velocity, own state, and local rays?
The scripted lead solves the task; this experiment tests whether BC is enough.

## Pilot (disclosed)

With 10 teacher episodes, 2 DAgger rounds ×10, MLP 2×64, 300 iterations, and
pilot seeds 120150–120169:

| Policy | Success | Steps | Final distance |
|---|---:|---:|---:|
| teacher | 1.00 | 926.0 | 0.96 |
| BC | 1.00 | 931.7 | 0.86 |
| DAgger round 0 | 1.00 | 926.0 | 0.96 |
| DAgger round 1 | 1.00 | 926.0 | 0.96 |

BC already saturates on the pilot block. The formal block reuses the standard
seeds and a 20-episode budget; this is a deterministic baseline audit, not a
generalization estimate.

## Method

- 2 drones; 100×100 plane; dt 0.05; max 1,200 steps.
- Shared target starts `(62, 50)`, velocity `(0.8, 0)`, reflecting at bounds.
- Scout index 0 sees the target within 30 and reports `(x, y)` once; delivery is
  delayed 30 steps.
- Receiver observation: 31 features = own 8 with target offsets zeroed + 16
  rays + role/report flag + report position + elapsed/max_steps + target
  velocity.
- Teacher: scripted `LeadReportPolicy` with motion prediction, velocity
  feedforward, and drag compensation.
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 20 teacher episodes (seeds 31000–31019); 2 DAgger rounds ×20
  (seeds 32000–32019, 33000–33019).
- Evaluation: seeds 110150–110169, one episode each.
- Baselines: teacher, BC, DAgger.
- Replay: actions + report metadata reproduce the joint state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 BC success | BC ≥0.80 |
| H3 DAgger success | DAgger ≥0.80 |
| H4 near teacher score | DAgger score ≥0.90 × teacher score |
| H5 one report | exactly 1 per episode |
| H6 replay/hash | exact |
| H7 cost | rows/training seconds reported |

## Freeze rule

- All gates pass: positive learned moving-target receiver; no automatic
  benchmark freeze.
- H1 fails: task/teacher regression; stop.
- H2/H3 fail: the observation/controller is not learnable; report the negative
  result and do not tune on test.
- H4 fails: success but poor tracking; report the mixed result.
- H5–H7 fail: reporting/determinism issue; fix before interpreting.
- Do not tune MLP size, DAgger budget, observation features, target path,
  velocity, delay, seeds, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim general delay/tracking/communication results.
- Add a learned reporter, noise, multi-report, assignment, or collision here.
- Mix drone and factory scores.
