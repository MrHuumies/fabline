# Experiment 0174 — BC/DAgger on randomized-target search

- **Status:** preregistered
- **Date:** 2026-12-05
- **Type:** world #2 / temporal partial-observation method
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_random_search_bc.py`
- **CLI:** `python -m fabline drone-random-search-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0070, ADR 0071, experiments 0172–0173

## Question

Does a feedforward BC policy fail on randomized-target search because the sweep
direction is not in the observation, while DAgger recovers the scripted search
policy from on-policy states?

## Pilot (disclosed)

- 100 teacher episodes, 2 DAgger rounds ×50, 64×64 MLP, 20 evaluation seeds.
- Teacher sweep: **10.3918 / 1.00 / 483.8 steps / 0.00 collisions**.
- BC: **0.5406 / 0.05 / 2398.3 steps / 0.00 collisions**.
- DAgger: **10.3918 / 1.00 / 480.5 steps / 0.00 collisions**.
- Training: 182,383 DAgger rows; 361.3 s.
- All seven gates pass in the pilot. The formal block reuses the 20 standard
  seeds and is a deterministic method audit, not a generalization estimate.

## Method

- Task: randomized target y ~ U(20,80), target hidden beyond 30 units.
- Teacher: stateful sweep policy (virtual pass, vertical sweep, target homing).
- Features: 28-feature local observation; sweep direction is not observed.
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 100 teacher episodes; 2 DAgger rounds ×50 student episodes.
- Baselines: hover, random, privileged PD, teacher, BC, DAgger.
- Replay: DAgger actions on seed 110150 with the random-target layout reproduce
  the final state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 BC fails | BC ≤0.20 |
| H3 DAgger success | DAgger ≥0.90 |
| H4 DAgger gain | DAgger ≥ BC +0.50 |
| H5 near teacher score | DAgger ≥0.90 × teacher score |
| H6 replay/hash | exact |
| H7 cost | rows/episodes/seconds reported |

## Freeze rule

- All gates pass: positive temporal/partial-observation method result; no
  automatic benchmark freeze.
- H1 fails: teacher/task issue; stop.
- H2 fails: BC does not fail; the temporal challenge is not established; report.
- H3/H4 fail: DAgger does not recover; report a negative result.
- H5 fails: success is high but score is far below teacher; report.
- H6 fails: determinism/replay issue; stop and fix.
- H7 fails: reporting issue.
- Do not tune MLP size, DAgger rounds, seeds, target range, beacon, or sweep path
  on test.

## Do not

- Freeze a drone benchmark.
- Claim sim-to-real or general continuous control.
- Add new layouts, sensors, or multi-agent coverage in this experiment.
- Hide the feedforward BC failure.
