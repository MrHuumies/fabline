# Experiment 0221 — Shared local-view BC/DAgger on four-drone corridor swap

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / learned multi-drone baseline on corridor collision swap
- **Task:** `world.drone.corridor-swap.v1`
- **Code:** `src/fabline/harness/drone_corridor_swap_local_bc.py`
- **CLI:** `python -m fabline drone-corridor-swap-local-bc`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0050, ADR 0067, ADR 0103, ADR 0104, ADR 0105,
  experiments 0216–0220

## Question

Can a shared per-drone local-view policy learn four-drone corridor-swap
avoidance from a settle-aware all-pairs teacher under canonical collision
physics, beyond the earlier antipodal-circle crossing? Each drone sees its own
state/target and relative positions of the other three drones within sensor
range 60 (17 features). Training/evaluation use canonical collision radius 1.0;
student collisions terminate episodes. We also need a teacher that settles
robustly on the corridor geometry.

## Pilot (disclosed)

**Teacher robustness finding:** the 0220 audit used `settle_radius=5` and passed
its fresh seeds 250150–250169, but validation seed 260165 exposed a rare
deadlock (teacher success 0.95, final distance 3.12) because two right-side
targets were 8.71 apart and the avoidance equilibrium sat just outside the
5-unit settle region. A validation-only sweep over seeds 260000–260199 gave:

| settle_radius | teacher success | collisions | min min sep |
|---:|---:|---:|---:|
| 5 | 0.99 | 0.00 | 7.15 |
| 6 | 1.00 | 0.00 | 6.79 |
| 7 | 1.00 | 0.00 | 7.15 |
| 8 | 1.00 | 0.00 | 7.15 |
| 9 | 1.00 | 0.00 | 7.15 |
| 10 | 1.00 | 0.00 | 6.88 |
| 12 | 1.00 | 0.00 | 2.76 |
| 15 | 0.94 | 0.06 | 0.76 |

`teacher_settle_radius=7.0` was chosen on validation before inspecting formal
seeds 270150–270169; 0220 task geometry/canonical state is unchanged, and this
is a teacher baseline parameter for 0221.

**Learned baseline pilot** with teacher settle radius 7 on validation seeds
260150–260169; 20 teacher episodes seeds 31000–31019, then 2 DAgger rounds ×20
(seeds 32000 / 33000); hidden 64×64 MLP, max_iter 300, sensor range 60,
collision radius 1; rows 34,316 → 154,316 → 189,592; 146.9 s total.

| Policy (260150–260169) | Score | Task success | World success | Collisions | Mean min sep | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| teacher | 10.4183 | 1.00 | 1.00 | 0.00 | 9.07 | 7.15 | 433.8 |
| local BC | 0.7721 | 0.05 | 0.05 | 0.95 | 1.36 | 0.84 | 1433.7 |
| local DAgger | 10.4180 | 1.00 | 1.00 | 0.00 | 9.38 | 6.46 | 436.6 |

Pilot DAgger matches teacher score and success with zero collisions; BC fails.
Replay local DAgger seed 260150: 439 actions, exact.

## Method

- Task `world.drone.corridor-swap.v1`: four drones on one seeded corridor lane
  swap left/right pairs (geometry as 0220; no canonical state change).
- Teacher: settle-aware all-pairs `CorridorSwapPD` with `settle_radius=7.0`
  (`teacher_settle_radius`), avoid radius 25, repulsion 4.0, side gain 4.0.
- Shared local observation (17 features): own normalized position, velocity,
  battery, alive, target offset (8), plus relative position/visibility of the
  other three drones in stable ID order (3×3); masked outside sensor range 60.
- Shared MLP policy (StandardScaler + 2×64 MLPRegressor, max_iter 300,
  random_state 0) predicts each drone's 2D action.
- Training under canonical collision: 20 teacher episodes seeds 31000–31019,
  2 DAgger rounds ×20 seeds 32000–32019 and 33000–33019.
- Baselines: independent PD, settle-aware teacher, hover, per-seed random,
  local BC, local DAgger.
- Formal evaluation: fresh seeds 270150–270169 (not inspected before this
  pre-registration); replay local DAgger seed 270150 at radius 1.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | task success ≥0.80, collisions ≤0.05, min sep ≥4 |
| H2 independent fails | task success ≤0.20, collisions ≥0.80 |
| H3 local BC fails | task success ≤0.20 |
| H4 local DAgger success | task success ≥0.80, world success ≥0.80 |
| H5 local DAgger collision | collisions ≤0.05 |
| H6 local DAgger min separation | min min separation ≥4 × collision_radius (4.0) |
| H7 local DAgger near teacher | mean score ≥0.85 × teacher mean score |
| H8 local DAgger over BC | task success ≥ BC +0.20 |
| H9 hover/random fail | both task success ≤0.20 |
| H10 replay/hash | exact |
| H11 cost | episodes/rounds/rows/seconds reported |

## Freeze rule

- All gates pass: shared local-view BC/DAgger is a valid learned corridor
  baseline; no benchmark freeze.
- H1/H2 fail: task/baseline invalid; stop.
- H3–H9 fail: report honestly; do not change architecture, sensor range,
  epochs, features, seeds, settle radius, or gate on test.
- H10/H11 fail: determinism/reporting issue; fix before interpreting.
- Do not tune hidden size, max_iter, DAgger budget, train seeds, sensor range,
  features, task geometry, or formal seeds; do not freeze a benchmark.

## Do not

- Add benchmark freeze or expected-summary surface; frozen `drone-v0.1` is
  untouched.
- Change default world behavior or collision radius.
- Mix drone and factory scores.
