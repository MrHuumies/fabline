# Experiment 0221 — Shared local-view BC/DAgger on four-drone corridor swap

- **Status:** complete (positive learned neighborhood baseline on the corridor
  collision task; all gates pass; no benchmark freeze; frozen `drone-v0.1`
  untouched)
- **Date:** 2026-12-16
- **Type:** world #2 / learned multi-drone baseline on corridor collision swap
- **Task:** `world.drone.corridor-swap.v1`
- **Code:** `src/fabline/harness/drone_corridor_swap_local_bc.py`
- **CLI:** `python -m fabline drone-corridor-swap-local-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0050, ADR 0067, ADR 0103, ADR 0104, ADR 0105,
  experiments 0216–0220

## Result in one paragraph

**A shared 17-feature local-view BC/DAgger policy learns the four-drone
corridor-swap task under canonical collision physics when given a robust
settle-aware teacher.** On fresh seeds 270150–270169, teacher and local DAgger
both reach **1.00 task/world success / 0.00 collisions**; DAgger achieves
**min separation 6.97 / mean min separation 9.59 / 440.0 steps / score
10.4181** vs teacher **6.97 / 9.47 / 436.0 / 10.4183**. Local BC trained on
teacher episodes alone fails (0.00 success, 1.00 collisions, min sep 0.086);
two DAgger rounds recover the teacher. All eleven gates pass; replay exact; no
benchmark freeze.

## Teacher-robustness finding (disclosed pilot)

The 0220 task audit used `settle_radius=5.0` and passed on its fresh seeds
250150–250169, but validation seed 260165 exposed a rare deadlock (teacher
0.95 success, final distance 3.12) because two right-side targets were 8.71
apart and the avoidance equilibrium sat just outside the 5-unit settle region.
A validation-only sweep over seeds 260000–260199 gave teacher success 0.99 at
settle 5, 1.00 at settle 6–10 (min min sep 6.79–7.15), and 0.94 at settle 15.
`teacher_settle_radius=7.0` was selected on validation before inspecting
formal seeds 270150–270169. The 0220 task geometry/canonical state is
unchanged; `settle_radius` is a policy parameter for the 0221 teacher.

## Method

- Task `world.drone.corridor-swap.v1`: four drones on one seeded corridor lane
  swap left/right pairs (0220 geometry; canonical collision radius 1.0, 1,500
  max steps).
- Teacher: settle-aware all-pairs `CorridorSwapPD` (`kp=0.2`, `kd=0.5`, avoid
  radius 25, repulsion 4.0, side gain 4.0, `teacher_settle_radius=7.0`).
- Shared local observation (17 features): own normalized position, velocity,
  battery, alive, target offset (8), plus relative position/visibility of the
  other three drones in stable ID order (3×3); masked outside sensor range 60.
- Shared MLP policy (StandardScaler + 2×64 MLPRegressor, max_iter 300,
  random_state 0) predicts each drone's 2D action.
- Training under canonical collision: 20 teacher episodes seeds 31000–31019,
  then two DAgger rounds ×20 episodes seeds 32000–32019 and 33000–33019
  (34,316 → 154,316 → 189,592 rows).
- Baselines: independent PD, settle-aware teacher, hover, per-seed random,
  local BC, local DAgger.
- Formal evaluation on fresh seeds 270150–270169; replay local DAgger seed
  270150 at collision radius 1. Frozen `drone-v0.1` untouched; no benchmark
  freeze.

## Formal results

| Policy | Score | Task success | World success | Collisions | Mean min sep | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.2095 | 0.00 | 0.00 | 1.00 | 0.06 | 0.002 | 135.4 |
| teacher | 10.4183 | 1.00 | 1.00 | 0.00 | 9.47 | 6.97 | 436.0 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 13.34 | 9.51 | 1500.0 |
| random | -0.0196 | 0.00 | 0.00 | 0.10 | 7.21 | 0.95 | 1500.0 |
| local BC | 0.2558 | 0.00 | 0.00 | 1.00 | 0.91 | 0.086 | 1488.0 |
| local DAgger | 10.4181 | **1.00** | 1.00 | 0.00 | 9.59 | 6.97 | 440.0 |

DAgger rounds: round 1 rows 154,316, success 0.95, collisions 0.00, min sep
4.62, score 9.9138, steps 506.6; round 2 rows 189,592, success 1.00,
collisions 0.00, min sep 6.97, score 10.4181, steps 440.0. Training/eval
186.1 s; replay seed 270150, 430 actions, hash
`6361ea5d3b49547f93c3faa872084fbdcf67d999803381ac85b3d29ba5a0ba30`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | success ≥0.80, collisions ≤0.05, min sep ≥4 | **pass**, 1.00 / 0.00 / 6.97 |
| H2 independent fails | success ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 local BC fails | success ≤0.20 | **pass**, 0.00 |
| H4 local DAgger success | task/world success ≥0.80 | **pass**, 1.00 / 1.00 |
| H5 local DAgger collision | collisions ≤0.05 | **pass**, 0.00 |
| H6 local DAgger min separation | min sep ≥4 × radius | **pass**, 6.97 |
| H7 local DAgger near teacher | score ≥0.85 × teacher | **pass**, 10.4181 vs 10.4183 |
| H8 local DAgger over BC | success ≥ BC +0.20 | **pass**, +1.00 |
| H9 hover/random fail | both success ≤0.20 | **pass**, 0.00 / 0.00 |
| H10 replay/hash | exact | **pass** |
| H11 cost | rows/rounds/seconds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Learned local multi-drone control succeeds on a second collision geometry.**
  Unlike the mixed 0219 circular-crossing baseline, the corridor task with a
  robust settle-aware teacher gives 1.00 DAgger success and near-teacher score.
- **BC alone is unsafe, DAgger is required.** Local BC collides in 1.00 of
  episodes; two DAgger rounds eliminate collisions and match teacher.
- **Teacher settling matters.** `settle_radius=5` has a rare validation
  deadlock; settle radius 7 is robust across 200 validation seeds and fresh
  formal seeds. The 0220 task contract/canonical state was not changed.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; this is
  a candidate for a future benchmark version.
- **No benchmark freeze.**

## Next

1. Corridor collision-radius or geometry sweep if the learned baseline shows a
   meaningful margin/discriminator.
2. Future benchmark version (`drone-v0.2`) if the corridor task is promoted;
   do not modify frozen `drone-v0.1`.
3. Do not tune hidden size, max_iter, DAgger budget, sensor range,
   teacher_settle_radius, geometry, or formal seeds.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-corridor-swap.md`](../../tasks/drone-corridor-swap.md)
- RFC: [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md)
- Raw results: `results/drone-corridor-swap-local-bc/` (ignored)
