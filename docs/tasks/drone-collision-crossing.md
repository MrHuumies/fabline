# Task card — drone four-drone canonical collision crossing

- **Task ID:** `world.drone.collision-crossing.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0218); independent PD collides/dies,
  all-pairs separation-aware PD succeeds; no learned baseline; no benchmark
  freeze
- **World:** `drone` world #2 (2D point-mass, 4 drones, opt-in collision)
- **Owner:** FABLINE
- **Date:** 2026-12-16
- **RFC:** [`0050-drone-collision.md`](../rfcs/0050-drone-collision.md),
  [`0049-drone-separation.md`](../rfcs/0049-drone-separation.md)
- **ADR:** [`0096-drone-collision-crossing.md`](../decisions/0096-drone-collision-crossing.md),
  [`0094-drone-collision-swap.md`](../decisions/0094-drone-collision-swap.md),
  [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

Four drones start on a seeded circle around a common center and must swap to
antipodal targets, so all four independent paths cross at the center with
canonical pair collision enabled (radius 1.0). Independent PD drives all four
through the center and kills them; an all-pairs separation-aware policy uses
repulsion plus right-of-heading side force against every other drone to pass
around with zero collisions. Canonical collision is opt-in via
`DroneConfig.drone_collision_radius`; default 0.0 preserves existing behavior.

## Contract

- 4 drones; 100×100 plane; no obstacles; max 1,500 steps; target_radius 1.0;
  canonical `drone_collision_radius=1.0`; no task-layer separation check.
- Seeded state: `center_x`, `center_y ~ U(45, 55)`, spawn radius `~ U(22, 28)`,
  base angle in `{0, π/4, π/2, 3π/4}`; drones spaced 90° apart; each target is
  the antipodal point across the center; formal seeds 200150–200169.
- Canonical step: any alive pair at distance ≤1.0 becomes dead (vx=vy=0)
  before success/done; success requires all four alive and within target
  radius.
- Task success = world success; collision rate = any drone dead; report min
  pairwise separation across all six pairs.
- Policies: independent PD, all-pairs separation-aware PD (`kp=0.2`, `kd=0.5`,
  avoid radius 35, repulsion 3.0, side gain 4.0), hover, per-seed random.
- Replay metadata records collision radius and policy; canonical replay hash
  must match.

## Baselines

| Policy | Rule |
|---|---|
| independent | PD to own target; no mutual avoidance |
| separation_aware | same PD + radial repulsion and right-hand side force against every other drone within avoid radius 35 |
| hover | zero action |
| random | per-seed uniform random actions |

## Results — 0218

| Policy | Score | Task success | World success | Collisions | Mean min sep | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.1718 | 0.00 | 0.00 | 1.00 | 0.67 | 0.31 | 99.5 |
| separation-aware | 10.3433 | **1.00** | 1.00 | 0.00 | 12.82 | 7.81 | 342.9 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 35.03 | 31.23 | 1500.0 |
| random | -0.0340 | 0.00 | 0.00 | 0.05 | 14.22 | 0.99 | 1500.0 |

Formal fresh seeds 200150–200169; 80 episodes (20 seeds × 4 policies);
replay exact: seed 200150, 322 actions, hash
`4adc33088274f1bfef97f530fce8e606980bd91cf7bba8108979c2bd36ec7ec4`.

## Gates

| Gate | Threshold | 0218 |
|---|---|---|
| H1 collision active | independent collisions ≥0.80, success ≤0.20 | pass, 1.00 / 0.00 |
| H2 separation-aware success | success ≥0.80, world success ≥0.80, collisions ≤0.05 | pass, 1.00 / 1.00 / 0.00 |
| H3 separation gap | ≥ +0.60 | pass, +1.00 |
| H4 hover/random fail | both ≤0.20 | pass, 0.00 / 0.00 |
| H5 separation-aware margin | min sep ≥4 × collision radius | pass, 7.81 |
| H6 replay/hash | exact | pass |
| H7 cost | rows/params reported | pass |

## Known pitfalls

- **All-pairs policy gains differ from the two-drone task.** The 0207
  avoid-radius 60 / repulsion 1 / side-gain 3 setting stalls symmetric
  four-way crossings; this task uses 35 / 3 / 4, selected on pilot seeds
  180150–180169 with a 190150–190169 stability check.
- **No learned multi-drone baseline yet.** Scripted audit only; learned local
  views for n=4 are open.
- **Random can collide.** Random task success is 0.00 with one collision in 20
  episodes (collision rate 0.05).
- **One symmetric four-way geometry, one collision radius, four policies.**
- Not a benchmark; do not mix with factory scores.
- Do not tune gains, geometry, formal seeds, task, or world defaults on test.

## Next

1. Learned multi-drone local-view baseline.
2. Collision-radius sweep or larger-n crossing variant under RFC 0050.
3. Formation/corridor collision variant if a learned baseline shows a real
   multi-agent gap.

## Version

`world.drone.collision-crossing.v1` / 0.1.0. Not a frozen benchmark.
