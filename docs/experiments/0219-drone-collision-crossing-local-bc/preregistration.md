# Experiment 0219 — Shared local-view BC/DAgger on four-drone collision crossing

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / learned multi-drone baseline on canonical collision crossing
- **Task:** `world.drone.collision-crossing.v1`
- **Code:** `src/fabline/harness/drone_collision_crossing_local_bc.py`
- **CLI:** `python -m fabline drone-collision-crossing-local-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0050, ADR 0067, ADR 0096, ADR 0097, experiments 0211–0218

## Question

Can a factored shared per-drone local-view policy learn four-drone collision
avoidance from the all-pairs separation-aware teacher under canonical collision
physics? Each drone sees its own state, target offset, and relative positions
of the other three drones when within sensor range 60 (17 features total).
Training and evaluation both use `drone_collision_radius=1.0`, so a student
collision terminates the episode canonically. Does BC/DAgger reduce collisions
and recover task success near the teacher.

## Pilot (disclosed)

Pilot eval seeds 210150–210169; training seeds 31000–31019 (20 teacher
episodes), then two DAgger rounds ×20 episodes from seeds 32000+/33000+;
hidden 64×2 MLP, max_iter 300, sensor range 60, collision radius 1. Pilot
rows: 26,080 teacher → 197,448 final DAgger; training + eval 118.9 s.

| Policy (210150–210169) | Score | Task success | World success | Collisions | Mean min sep | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| teacher | 10.3516 | 1.00 | 1.00 | 0.00 | 11.79 | 7.80 | 331.7 |
| local BC | 2.5902 | 0.25 | 0.25 | 0.00 | 6.76 | 1.11 | 1213.8 |
| local DAgger | 9.3504 | 0.90 | 0.90 | 0.00 | 10.52 | 6.34 | 486.7 |

The pilot shows BC is weak/slow but non-colliding, and two DAgger rounds recover
0.90 task success with 6.34 min separation and no collisions.

## Method

- Task `world.drone.collision-crossing.v1` exactly as 0218 (four drones on a
  seeded circle around a center, antipodal targets, collision radius 1.0,
  1,500 max steps, no task-layer separation check).
- Shared factored local observation (17 features): own normalized position,
  velocity, battery, alive flag, target offset (8), plus relative position and
  visibility of each of the other three drones in stable ID order (3 × 3 = 9);
  masked other offsets are zero outside sensor range 60.
- Shared MLP policy (StandardScaler + 2×64 MLPRegressor, max_iter 300,
  random_state 0) predicts each drone's 2D action from its local observation.
- Training under canonical collision: 20 teacher episodes seeds 31000–31019,
  then 2 DAgger rounds ×20 episodes seeds 32000–32019 and 33000–33019.
- Baselines: independent PD, teacher, hover, per-seed random, local BC, local
  DAgger.
- Formal evaluation on fresh seeds 220150–220169 (not inspected before this
  pre-registration); replay local DAgger seed 220150 at collision radius 1.
- No change to world/task defaults; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | task success ≥0.80, collisions ≤0.05 |
| H2 independent fails | task success ≤0.20, collisions ≥0.80 |
| H3 local BC success | task success ≥0.10, collisions ≤0.10 |
| H4 local DAgger success | task success ≥0.80, world success ≥0.80 |
| H5 local DAgger collision | collisions ≤0.05 |
| H6 local DAgger min separation | min min separation ≥4 × collision_radius (4.0) |
| H7 local DAgger near teacher | mean score ≥0.85 × teacher mean score |
| H8 local DAgger over BC | task success ≥ BC +0.20 |
| H9 hover/random fail | both task success ≤0.20 |
| H10 replay/hash | exact |
| H11 cost | episodes/rounds/rows/seconds reported |

## Freeze rule

- All gates pass: shared local-view BC/DAgger is a valid learned multi-drone
  collision baseline; no benchmark freeze.
- H1/H2 fail: task/baseline invalid; stop.
- H3/H4–H9 fail: report honestly; do not change architecture, sensor range,
  epochs, features, seeds, or gate on test.
- H10/H11 fail: determinism/reporting issue; fix before interpreting.
- Do not tune hidden size, max_iter, DAgger budget, seed starts, sensor range,
  features, task geometry, or formal seeds.

## Do not

- Add benchmark freeze or expected-summary surface.
- Change default world behavior or collision radius.
- Mix drone and factory scores.
