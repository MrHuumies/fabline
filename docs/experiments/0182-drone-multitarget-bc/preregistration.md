# Experiment 0182 — Centralized joint BC/DAgger on two-target search

- **Status:** preregistered
- **Date:** 2026-12-08
- **Type:** world #2 / multi-agent imitation baseline
- **Task:** `world.drone.multitarget-search.v1` (0181)
- **Code:** `src/fabline/harness/drone_multitarget_bc.py`
- **CLI:** `python -m fabline drone-multitarget-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0074, experiment 0181

## Question

Can a centralized joint policy imitate the independent per-drone multi-sweep
teacher on the two-drone, two-target search task, and does DAgger close the joint
drift?

## Pilot (disclosed)

- 100 teacher episodes, 2 DAgger rounds ×50, 64×64 joint MLP.
- Teacher multi-sweep: **10.3881 / 1.00 / 594.0 steps / 0.00 collisions**.
- Joint BC: **5.2925 / 0.50 / 1544.5 steps / 0.00 collisions**.
- Joint DAgger: **10.3879 / 1.00 / 594.1 steps / 0.00 collisions**.
- Training: 60,013 teacher rows; 185,638 DAgger rows; 295.5 s.
- The pilot is positive for DAgger; BC is exactly at the 0.50 gate. The formal
  block reuses the 20 standard seeds and is a deterministic method audit, not a
  generalization estimate.

## Method

- Task: 2 drones, 2 hidden targets, shared offset gap, 16 rays per drone.
- Observation: 52-feature joint local observation; target offsets hidden >30.
- Action: joint 4D continuous thrust, reshaped to `(2, 2)`.
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 100 teacher episodes; 2 DAgger rounds ×50 student episodes.
- Baselines: hover, random, privileged PD, teacher multi-sweep, joint BC, joint
  DAgger.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: joint DAgger actions on seed 110150 reproduce the joint state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 joint BC success | joint BC ≥0.50 |
| H3 joint DAgger success | joint DAgger ≥0.80 |
| H4 near teacher score | joint DAgger ≥0.90 × teacher score |
| H5 replay/hash | exact |
| H6 cost | rows/episodes/seconds reported |

## Freeze rule

- All gates pass: positive centralized joint baseline; no automatic benchmark
  freeze.
- H1 fails: task/teacher issue; stop.
- H2 fails: joint BC does not reach the pilot floor; report.
- H3/H4 fail: joint DAgger does not recover; report a negative result.
- H5 fails: determinism/replay issue; stop and fix.
- H6 fails: reporting issue.
- Do not tune MLP size, DAgger rounds, seeds, target task, or teacher on test.

## Do not

- Freeze a drone benchmark.
- Claim communication, assignment, or coordination from a centralized joint
  policy.
- Add drone-drone collision or report channels in this experiment.
- Hide a negative or saturated result.
