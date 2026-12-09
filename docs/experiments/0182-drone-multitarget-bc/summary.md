# Experiment 0182 — Centralized joint BC/DAgger on two-target search

- **Status:** complete (positive centralized joint baseline; no benchmark freeze)
- **Date:** 2026-12-08
- **Type:** world #2 / multi-agent imitation baseline
- **Task:** `world.drone.multitarget-search.v1` (0181)
- **Code:** `src/fabline/harness/drone_multitarget_bc.py`
- **CLI:** `python -m fabline drone-multitarget-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0074, experiment 0181

## Result in one paragraph

**A centralized joint MLP imitates the independent multi-sweep teacher, and
DAgger closes the BC gap.** Joint BC reaches **0.50 success / 5.2925 score /
1544.5 steps**; two DAgger rounds ×50 recover **1.00 / 10.3879 / 594.1**,
matching the teacher **1.00 / 10.3881 / 594.0**. All six gates pass, including
exact joint replay hash. This is a centralized joint policy, not communication
or assignment. No benchmark freeze.

## Method

- Task: 2 drones, 2 hidden targets, shared gap, 16 rays per drone.
- Observation: 52-feature joint local observation; targets hidden >30.
- Action: joint 4D continuous thrust, reshaped to `(2, 2)`.
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 100 teacher episodes (60,013 rows); 2 DAgger rounds ×50 student
  episodes (185,638 rows total); 320.6 s.
- Evaluation: seeds 110150–110169, one episode each.
- Baselines: hover, random, privileged PD, teacher multi-sweep, joint BC, joint
  DAgger.
- Replay: joint DAgger actions on seed 110150 reproduce the joint state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 55.47 |
| random | -0.0235 | 0.00 | 0.85 | 1683.9 | 58.80 |
| PD (privileged) | 0.1284 | 0.00 | 1.00 | 913.0 | 37.32 |
| teacher multi-sweep | 10.3881 | 1.00 | 0.00 | 594.0 | 0.59 |
| joint BC | 5.2925 | **0.50** | 0.00 | 1544.5 | 14.11 |
| **joint DAgger (2×50)** | **10.3879** | **1.00** | **0.00** | **594.1** | **0.61** |

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 joint BC success | joint BC ≥0.50 | **pass**, 0.50 |
| H3 joint DAgger success | joint DAgger ≥0.80 | **pass**, 1.00 |
| H4 near teacher score | joint DAgger ≥0.90 × teacher | **pass**, equal |
| H5 replay/hash | exact | **pass** |
| H6 cost | rows/episodes/seconds reported | **pass**, 185,638 rows / 320.6 s |

`positive = true`; no benchmark freeze.

## Interpretation

- **Centralized joint imitation works.** BC is 0.50; DAgger reaches teacher
  parity.
- **DAgger is doing real work.** The joint BC policy is only half-successful,
  but on-policy correction closes the gap.
- **This is not communication or assignment.** The policy sees both drones and
  outputs both actions centrally.
- **No drone-drone collision or shared reports.** Those are separate contracts.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. A shared report/communication task is 0183: report 1.00 vs no-report 0.00,
   one message.
2. Or a drone-drone collision/formation mechanic.
3. Do not tune MLP size, DAgger rounds, seeds, or the task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-multitarget-search.md`](../../tasks/drone-multitarget-search.md)
- Raw results: `results/drone-multitarget-bc/` (ignored)
