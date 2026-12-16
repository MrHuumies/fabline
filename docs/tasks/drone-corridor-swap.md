# Task card — drone four-drone corridor swap

- **Task ID:** `world.drone.corridor-swap.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0220); independent PD collides/dies,
  settle-aware separation-aware PD succeeds; no learned baseline yet; no
  benchmark freeze; `drone-v0.1` untouched
- **World:** `drone` world #2 (2D point-mass, 4 drones, opt-in collision)
- **Owner:** FABLINE
- **Date:** 2026-12-16
- **RFC:** [`0050-drone-collision.md`](../rfcs/0050-drone-collision.md),
  [`0049-drone-separation.md`](../rfcs/0049-drone-separation.md)
- **ADR:** [`0104-drone-corridor-swap.md`](../decisions/0104-drone-corridor-swap.md),
  [`0103-drone-v01-freeze.md`](../decisions/0103-drone-v01-freeze.md),
  [`0096-drone-collision-crossing.md`](../decisions/0096-drone-collision-crossing.md),
  [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

Four drones ride a single seeded horizontal lane: two start on the left
(left-rear and left-front) and two on the right (right-rear and right-front),
and each left/right pair swaps to opposite-side positions across the corridor.
Straight independent PD paths collide in the shared lane and kill the drones;
a settle-aware all-pairs separation-aware policy routes around and settles to
the swapped targets. Canonical collision is opt-in via
`DroneConfig.drone_collision_radius`; default 0.0 preserves existing behavior.

## Contract

- 4 drones; 100×100 plane; no obstacles; max 1,500 steps; target_radius 1.0;
  canonical `drone_collision_radius=1.0`; no task-layer separation check.
- Seeded state: lane `y ~ U(40, 60)`; ordered x starts left-rear `8–16`,
  left-front `24–32`, right-front `68–76`, right-rear `84–92`; drones ordered
  `(left_rear, left_front, right_rear, right_front)` and targets swap each
  pair to its opposite-side position; formal seeds 250150–250169.
- Canonical step: any alive pair at distance ≤1.0 becomes dead (vx=vy=0)
  before success/done; success requires all four alive and within target
  radius.
- Task success = world success; collision rate = any drone dead; report min
  pairwise separation across all six pairs.
- Policies: independent PD, settle-aware all-pairs separation-aware PD
  (`kp=0.2`, `kd=0.5`, avoid radius 25, repulsion 4.0, side gain 4.0, settle
  radius 5.0), hover, per-seed random. Within 5 units of its own target a
  drone stops applying mutual avoidance and settles; moving drones still avoid
  it.
- Replay metadata records collision radius, avoidance/settle parameters, and
  policy; canonical replay hash must match.

## Baselines

| Policy | Rule |
|---|---|
| independent | PD to own target; no mutual avoidance |
| separation_aware | same PD + radial repulsion and right-hand side force against every other drone within avoid radius 25, disabled within 5 units of own target |
| hover | zero action |
| random | per-seed uniform random actions |

## Results — 0220

| Policy | Score | Task success | World success | Collisions | Mean min sep | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.2120 | 0.00 | 0.00 | 1.00 | 0.09 | 0.003 | 136.7 |
| separation-aware | 10.4237 | **1.00** | 1.00 | 0.00 | 9.33 | 7.62 | 486.1 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 14.59 | 9.38 | 1500.0 |
| random | -0.0006 | 0.00 | 0.00 | 0.05 | 6.48 | 0.99 | 1500.0 |

Formal fresh seeds 250150–250169; 80 episodes (20 seeds × 4 policies); replay
exact: seed 250150, 447 actions, hash
`174fe008bf408a24939b8de44e1ce588aa24d17f2c4ac3339086591188131b47`.

## Gates

| Gate | Threshold | 0220 |
|---|---|---|
| H1 collision active | independent collisions ≥0.80, success ≤0.20 | pass, 1.00 / 0.00 |
| H2 separation-aware success | success ≥0.80, world success ≥0.80, collisions ≤0.05 | pass, 1.00 / 1.00 / 0.00 |
| H3 separation gap | ≥ +0.60 | pass, +1.00 |
| H4 hover/random fail | both ≤0.20 | pass, 0.00 / 0.00 |
| H5 separation-aware margin | min sep ≥4 × collision radius | pass, 7.62 |
| H6 replay/hash | exact | pass |
| H7 cost | rows/params reported | pass |

## Known pitfalls

- **Settle-aware teacher is task-specific.** Avoiding other drones is disabled
  within 5 units of a drone's own target; moving drones still avoid settled
  neighbors. This resolves the 0218/0219 parked-neighbor settling artifact and
  is not a change to `CorridorSwapPD` defaults or existing tasks.
- **No learned corridor baseline yet.** Shared local-view BC/DAgger is next.
- **One collinear corridor geometry, one collision radius, four policies.**
- **Frozen `drone-v0.1` is untouched.** This task is outside the frozen
  benchmark and requires a future benchmark version for inclusion.
- Not a benchmark; do not mix with factory scores.
- Do not tune gains, settle radius, geometry, formal seeds, task, or world
  defaults on test.

## Next

1. Shared local-view BC/DAgger baseline on corridor-swap (0221).
2. Corridor collision-radius or geometry sweep if warranted.
3. Formation/corridor progression only with a new pre-registration.

## Version

`world.drone.corridor-swap.v1` / 0.1.0. Not a frozen benchmark.
