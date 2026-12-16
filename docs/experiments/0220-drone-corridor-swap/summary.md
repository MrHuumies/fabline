# Experiment 0220 — Four-drone corridor-swap canonical collision task audit

- **Status:** complete (positive multi-drone corridor collision task audit;
  all gates pass; no benchmark freeze)
- **Date:** 2026-12-16
- **Type:** world #2 / canonical multi-drone corridor collision task audit
- **Task:** `world.drone.corridor-swap.v1`
- **Code:** `src/fabline/harness/drone_corridor_swap.py`
- **CLI:** `python -m fabline drone-corridor-swap`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` is untouched
- **Related:** RFC 0050, ADR 0067, ADR 0103, ADR 0104, experiments 0216–0219

## Result in one paragraph

**A four-drone single-lane corridor swap is a clean canonical collision task
with a settle-aware scripted teacher.** On fresh seeds 250150–250169 with
`drone_collision_radius=1.0`, independent PD collides in **1.00 of episodes**
(task/world success 0.00, min separation 0.003, mean steps 136.7).
The separation-aware teacher reaches **1.00 task/world success / 0.00
collisions / min separation 7.62 / mean min separation 9.33 / 486.1 steps /
10.4237 score**; hover and random fail (random collisions 0.05). All seven
gates pass; replay exact; frozen `drone-v0.1` untouched; no benchmark freeze.

## Method

- Task `world.drone.corridor-swap.v1`: four drones on one seeded horizontal
  lane `y ~ U(40, 60)`, ordered x starts: left-rear `8–16`, left-front
  `24–32`, right-front `68–76`, right-rear `84–92`; drones are ordered
  `(left_rear, left_front, right_rear, right_front)` and targets swap each
  pair to its opposite-side position across the corridor.
- Canonical collision radius 1.0; no task-layer separation check; task success
  = world success (all four alive and at targets); 1,500 max steps.
- Teacher: all-pairs right-of-heading repulsion/side force (`kp=0.2`, `kd=0.5`,
  avoid radius 25, repulsion 4.0, side gain 4.0) plus `settle_radius=5.0`:
  once within 5 units of its own target a drone stops applying mutual
  avoidance and settles, while moving drones still avoid it. This resolves the
  parked-neighbor settling artifact of 0218/0219 without changing the world.
- Pilot gains selected on 230150–230169 with stability check 240150–240169;
  formal fresh seeds 250150–250169 were not inspected before pre-registration.
- Replay separation-aware seed 250150; no change to default world behavior or
  frozen `drone-v0.1`; no learned baseline in this task audit; no benchmark
  freeze.

## Formal results

| Policy | Score | Task success | World success | Collisions | Mean min sep | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.2120 | 0.00 | 0.00 | 1.00 | 0.09 | 0.003 | 136.7 |
| separation-aware | 10.4237 | **1.00** | 1.00 | 0.00 | 9.33 | 7.62 | 486.1 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 14.59 | 9.38 | 1500.0 |
| random | -0.0006 | 0.00 | 0.00 | 0.05 | 6.48 | 0.99 | 1500.0 |

80 episodes (20 seeds × 4 policies); 4 drones per episode. Replay: seed
250150, 447 actions, hash
`174fe008bf408a24939b8de44e1ce588aa24d17f2c4ac3339086591188131b47`.
Final mean distance: independent 30.52, separation-aware 0.59, hover 60.51,
random 60.59.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 collision active | independent collision ≥0.80, success ≤0.20 | **pass**, 1.00 / 0.00 |
| H2 separation-aware success | success ≥0.80, world success ≥0.80, collisions ≤0.05 | **pass**, 1.00 / 1.00 / 0.00 |
| H3 separation gap | sep-aware ≥ independent +0.60 | **pass**, +1.00 |
| H4 hover/random fail | both success ≤0.20 | **pass**, 0.00 / 0.00 |
| H5 separation-aware margin | min sep ≥4 × collision_radius | **pass**, 7.62 ≥ 4 |
| H6 replay/hash | exact | **pass** |
| H7 cost | seeds/steps/radius/policies reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Corridor convoy swap resolves teacher settling.** The settle-aware policy
  ignores mutual avoidance within 5 units of its own target; moving drones
  still avoid settled drones. Teacher min separation 7.62 and mean separation
  9.33, with 1.00 success on fresh seeds.
- **Canonical all-pairs collision handles four single-lane drones.**
  Independent paths collide 1.00; the teacher passes with zero collisions.
- **Distinct geometry from 0218.** This is a collinear corridor convoy swap
  with two drones per direction, not an antipodal circle crossing; it exercises
  lane overtaking/pass decisions and settle behavior.
- **No learned baseline yet.** Testing a shared local-view BC/DAgger baseline
  on this corridor task is the next slice; no benchmark freeze.
- **Frozen `drone-v0.1` untouched.**

## Next

1. Shared local-view BC/DAgger baseline on the corridor-swap task.
2. Corridor collision-radius or geometry sweep if the learned baseline shows a
   meaningful margin/discriminator.
3. Do not tune gains, settle radius, geometry, seeds, task, or world defaults
   on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-corridor-swap.md`](../../tasks/drone-corridor-swap.md)
- RFC: [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md)
- Raw results: `results/drone-corridor-swap/` (ignored)
