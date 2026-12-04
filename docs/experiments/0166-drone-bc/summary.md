# Experiment 0166 — Behavior cloning + DAgger on drone waypoint

- **Status:** complete (positive learned baseline; no benchmark freeze)
- **Date:** 2026-12-04
- **Type:** world #2 / learned continuous control baseline
- **Task:** `world.drone.waypoint.v1`
- **Code:** `src/fabline/harness/drone_bc.py`
- **CLI:** `python -m fabline drone-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, experiments 0165

## Result in one paragraph

**DAgger matches the scripted PD teacher; plain BC is close but drifts.** BC
reaches **0.90 success / 9.2723 score / 428.2 steps**; two DAgger rounds reach
**1.00 / 10.31046 / 366.1 steps**, effectively equal to PD **1.00 / 10.31046 /
364.6 steps**. Hover/random fail every seed. All seven gates pass, including
exact replay hash. **No benchmark freeze.**

## Method

- Task: 1 drone, 100×100, dt 0.05, max 1,000 steps; seeds 110150–110169.
- Teacher: PD (`kp=0.1`, `kd=0.5`).
- Features: 12-feature global observation.
- Actions: 2D continuous thrust.
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 100 teacher episodes (37,223 rows); 2 DAgger rounds ×50 student
  episodes, 84,312 rows total.
- Evaluation: 20 seeds, one episode each.
- Replay: DAgger actions on seed 110150 reproduce the final state hash.

## Formal results

| Policy | Score | Success | Steps | Final distance |
|---|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 1000.0 | 44.90 |
| random | -0.0666 | 0.00 | 1000.0 | 54.33 |
| PD | **10.3105** | **1.00** | **364.6** | 0.995 |
| BC | 9.2723 | 0.90 | 428.2 | 6.391 |
| **DAgger** | **10.3105** | **1.00** | **366.1** | **0.995** |

Training time: 31.7 s; 84,312 rows.

## Gates

| Gate | Result |
|---|---|
| H1 teacher success | **pass**, 1.00 |
| H2 BC success | **pass**, 0.90 |
| H3 BC gap | **pass**, +1.00 over random |
| H4 DAgger success | **pass**, 1.00 |
| H5 near PD score | **pass**, 10.3105 ≥ 9.2794 |
| H6 replay/hash | **pass** |
| H7 cost | **pass**, 84,312 rows / 100+100 episodes / 31.7 s |

`positive = true`; no benchmark freeze.

## Interpretation

- **Continuous control is learnable from demonstrations.** BC alone is 0.90;
  DAgger closes the drift to PD parity.
- **The task is not yet a discriminator.** PD and DAgger both saturate success;
  this is a baseline, not a challenge.
- **No obstacles, sensors, noise, or multi-agent.** The next difficulty is
  local range/bearing views and obstacles.
- **Replay is exact.** The learned policy is deterministic at evaluation.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. Add local range sensors/obstacles; re-run the learned movement/control
   baseline.
2. Or add a multi-drone coverage task.
3. Do not tune MLP/DAgger on test.
4. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/drone-bc/` (ignored)
