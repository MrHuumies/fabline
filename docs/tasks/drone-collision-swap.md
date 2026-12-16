# Task card — drone canonical collision swap

- **Task ID:** `world.drone.collision-swap.v1`
- **Version:** 0.1.1
- **Status:** task audit positive (0216); independent PD collides/dies,
  separation-aware PD succeeds; collision-radius margin mapped (0217); selected
  for draft `drone-v0.1` scope (RFC 0051/ADR 0098); no learned collision-specific
  baseline; no benchmark freeze
- **World:** `drone` world #2 (2D point-mass, 2 drones, opt-in collision)
- **Owner:** FABLINE
- **Date:** 2026-12-16
- **RFC:** [`0050-drone-collision.md`](../rfcs/0050-drone-collision.md),
  [`0049-drone-separation.md`](../rfcs/0049-drone-separation.md)
- **ADR:** [`0098-drone-benchmark-scope.md`](../decisions/0098-drone-benchmark-scope.md),
  [`0095-drone-collision-swap-radius-sweep.md`](../decisions/0095-drone-collision-swap-radius-sweep.md),
  [`0094-drone-collision-swap.md`](../decisions/0094-drone-collision-swap.md),
  [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

Two drones swap positions head-on on a seeded lane with canonical drone–drone
collision enabled (radius 1.0). Independent PD drives them through each other
and kills both; separation-aware PD passes around and reaches the swapped
targets. Canonical collision is opt-in via `DroneConfig.drone_collision_radius`;
default 0.0 preserves existing behavior.

## Contract

- 2 drones; 100×100 plane; no obstacles; max 1,500 steps; target_radius 1.0;
  canonical `drone_collision_radius=1.0`; no task-layer separation check.
- Seeded state: lane `y ~ U(20, 80)`, left x ~ U(10, 25), right x ~ U(75, 90);
  seeds 110150–110169; drones start at opposite ends, targets are exact swaps.
- Canonical step: alive pairs at distance ≤1.0 both become dead (vx=vy=0),
  before success/done; success requires both alive and within target radius.
- Task success = world success; collision rate = any drone dead.
- Policies: independent PD, separation-aware PD (`kp=0.2`, `kd=0.5`, avoid
  radius 60, repulsion 1.0, side gain 3.0), hover, random.
- Replay metadata records collision radius and policy; canonical replay hash
  must match.

## Baselines

| Policy | Rule |
|---|---|
| independent | PD to own target; no mutual avoidance |
| separation_aware | same PD + radial repulsion and right-hand side force within avoid radius 60 |
| hover | zero action |
| random | per-seed uniform random actions |

## Results — 0216

| Policy | Score | Task success | World success | Collisions | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|
| independent | 0.2259 | 0.00 | 0.00 | 1.00 | 0.18 | 124.0 |
| separation-aware | 10.4491 | **1.00** | 1.00 | 0.00 | 9.94 | 291.3 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 54.75 | 1500.0 |
| random | -0.0221 | 0.00 | 0.00 | 0.00 | 19.82 | 1500.0 |

## Gates

| Gate | Threshold | 0216 |
|---|---|---|
| H1 collision active | independent collisions ≥0.80, success ≤0.20 | pass, 1.00 / 0.00 |
| H2 separation-aware success | success ≥0.80, collisions ≤0.05 | pass, 1.00 / 0.00 |
| H3 separation gap | ≥ +0.60 | pass, +1.00 |
| H4 hover/random fail | both ≤0.20 | pass, 0.00 |
| H5 separation-aware margin | min sep ≥4 × collision radius | pass, 9.94 |
| H6 replay/hash | exact | pass |
| H7 cost | rows/params reported | pass |

## Collision-radius sweep — 0217

At radius 1, independent PD collides 1.00 and dies; teacher/local DAgger
succeed 1.00/0.90 with 0 collisions. Teacher and local DAgger stay 1.00/0.90
through radius 8 (min sep 9.93/9.74), drop at 10 to 0.95/0.80 (collisions
0.05/0.10), and break at 12 (0.10/0.00 success, 0.90/0.90 collisions).
Independent collides 1.00 for radii ≥0.5 (0.65 at 0.25); local BC world
success 0.75 with collisions 0.20–0.25 at radii 2–10. All nine 0217 gates
pass; replay exact; no benchmark freeze.

## Known pitfalls

- **Collision is opt-in.** Default `drone_collision_radius=0.0` leaves all
  existing tasks and hashes unchanged; this task sets 1.0 explicitly.
- **No new canonical collision state field.** Death is represented by existing
  `DroneBody.alive`; the canonical state hash changes through it.
- **No learned collision-specific baseline yet.** Scripted audit and
  local-view radius sweep only; cross-swap learned baselines use the same
  teacher under task-layer separation (0207–0215).
- **Collision radius has ~1.7–1.9 margin above 1.** Radius 10 starts biting;
  radius 12 breaks teacher and DAgger.
- **One head-on lane, one geometry set, four policies.**
- Not a benchmark; do not mix with factory scores.
- Do not tune collision_radius, radii sweep, lane/ranges, gains, avoid radius,
  seeds, task, or world defaults on test.

## Next

1. Learned collision-specific baseline or recovery-after-collision variant.
2. Formation/corridor collision variant under RFC 0050.
3. Canonical multi-drone collision tests if n_drones > 2 tasks are added.

## Version

`world.drone.collision-swap.v1` / 0.1.1. Not a frozen benchmark.
