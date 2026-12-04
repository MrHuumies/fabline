# Task card — drone blocked waypoint

- **Task ID:** `world.drone.blocked-waypoint.v1`
- **Version:** 0.1.0
- **Status:** sensing-dependent task audit positive (0168); BC/DAgger positive
  but saturated (0169); no frozen benchmark
- **World:** `drone` world #2 (2D point-mass)
- **Owner:** FABLINE
- **Date:** 2026-12-04
- **RFC:** [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md),
  [`0068-drone-blocked-waypoint.md`](../decisions/0068-drone-blocked-waypoint.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

A drone starts on the left side of a plane and must reach a fixed target on the
right. A large circular obstacle blocks the direct route. Target-only control
collides; a 16-ray local range controller can steer around the obstacle.

## Contract

- 1 drone; 100×100 plane; dt 0.05; max 2,000 steps.
- One circular obstacle at (50, 50), radius 10.
- Seeded start: `x ~ U(8, 28)`, `y ~ U(15, 85)`; target (82, 50).
- Local observation: 12-feature global state + 16 normalized range rays,
  sensor range 20.0 (28 features total).
- Action: continuous thrust vector in `[-1, 1]^2`, clipped.
- Dynamics: thrust acceleration, linear drag, battery drain, bounds, obstacle
  collision.
- Target radius: 1.0.
- Success: within target radius before max steps.
- Reward: distance improvement plus success bonus.
- Seeds: 110150–110169; one episode per seed.
- Layout: task-layer content; `DroneState` carries the obstacle.

## Baselines

| Baseline | Rule |
|---|---|
| hover | zero thrust |
| random | seeded uniform thrust |
| pd | target/velocity feedback, no obstacle model |
| local potential | target attraction + 16-ray obstacle repulsion |

## Results — 0168

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2000.0 | 66.96 |
| random | 0.0466 | 0.00 | 0.05 | 1989.2 | 60.37 |
| PD (target-only) | 0.7047 | 0.05 | 0.95 | 125.5 | 38.01 |
| **local potential** | **10.4665** | **1.00** | **0.00** | **539.6** | **0.99** |

## Learned baseline (0169)

BC 64×64 from the local potential teacher reaches **1.00 success / 10.4665 /
526.2 steps / zero collisions**; two DAgger rounds reach **1.00 / 10.4665 /
546.1**. The teacher is 1.00 / 10.4665 / 539.6. BC already saturates the task,
so DAgger adds no measurable gain. All seven gates pass and replay is exact.
This is a positive baseline, not a challenge. See
[`experiments/0169-drone-block-bc`](../experiments/0169-drone-block-bc/summary.md).

## Gates

| Gate | Threshold | 0168 |
|---|---|---|
| H1 local success | local ≥0.80 | pass, 1.00 |
| H2 blind gap | local ≥ PD +0.50 | pass, +0.95 |
| H3 blind not trivial | PD ≤0.20 | pass, 0.05 |
| H4 local collision | local ≤0.20 | pass, 0.00 |
| H5 replay/hash | exact | pass |
| H6 cost | seeds/steps/rays reported | pass |

## Known pitfalls

- **One fixed layout.** This is a clean diagnostic, not a general obstacle
  course or planning benchmark.
- **The task is saturated for BC.** The learned policy matches the scripted
  teacher; DAgger adds no gain. Harder layout or observation limits are needed
  for a challenge.
- **The layout is task-layer content.** Replay needs seed + action log + layout
  config; the canonical state carries the obstacle.
- No sensor noise, delay, occlusion, or range dropouts.
- Point-mass/holonomic dynamics; no attitude or contact.
- Not a benchmark; do not mix with factory scores.
- Do not tune the obstacle, starts, target, rays, gains, or seeds on test.

## Next

1. A harder layout — see
   [`drone-gap-waypoint.md`](drone-gap-waypoint.md); 0170 adds an offset-gap
   wall, but its BC pilot also saturates.
2. An observation-limited variant (delayed target/rays, sensor dropout) is the
   next challenge.
3. Multi-drone coverage/communication later.

## Version

`world.drone.blocked-waypoint.v1` / 0.1.0. Not a frozen benchmark.
