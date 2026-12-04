# Task card — drone local range/bearing waypoint

- **Task ID:** `world.drone.local-waypoint.v1`
- **Version:** 0.1.0
- **Status:** task audit positive by its gates (0167), but **not yet a sensing
  discriminator**; no learned local policy; no frozen benchmark
- **World:** `drone` world #2 (2D point-mass)
- **Owner:** FABLINE
- **Date:** 2026-12-04
- **RFC:** [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

A drone must reach a target waypoint using continuous 2D thrust while a 16-ray
range sensor detects nearby circular obstacles. The task tests a local
range/bearing observation adapter and obstacle-aware scripted control before
adding a learned local policy or multi-agent coverage.

## Contract

- 1 drone; 100×100 plane; dt 0.05; max 2,000 steps.
- 6 circular obstacles, radius 3.0, clearance 8.0 from drone/target spawns.
- Local observation: 12-feature global state + 16 normalized range rays,
  sensor range 20.0 (28 features total).
- Action: continuous thrust vector in `[-1, 1]^2`, clipped.
- Dynamics: thrust acceleration, linear drag, battery drain, bounds, obstacle
  collision.
- Target radius: 1.0.
- Success: within target radius before max steps.
- Reward: distance improvement plus success bonus.
- Seeds: 110150–110169; one episode per seed.

## Baselines

| Baseline | Rule |
|---|---|
| hover | zero thrust |
| random | seeded uniform thrust |
| pd | target/velocity feedback, no obstacle model |
| local potential | target attraction + 16-ray obstacle repulsion |
| global potential | target attraction + obstacle-center repulsion (oracle) |

## Results — 0167

| Policy | Score | Success | Steps | Final distance |
|---|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 2000.0 | 44.90 |
| random | -0.0704 | 0.00 | 1784.3 | 54.86 |
| PD (target-only) | **8.7841** | **0.85** | 321.6 | 4.72 |
| local potential | 7.2991 | 0.70 | 771.4 | 2.61 |
| global potential | 7.7867 | 0.75 | 504.3 | 4.36 |

## Gates

| Gate | Threshold | 0167 |
|---|---|---|
| H1 local success | local ≥0.60 | pass, 0.70 |
| H2 local gap | local ≥ random +0.50 | pass, +0.70 |
| H3 random not trivial | random ≤0.20 | pass, 0.00 |
| H4 near global oracle | local ≥ global −0.10 | pass, 0.70 ≥ 0.65 |
| H5 global oracle | global ≥0.60 | pass, 0.75 |
| H6 replay/hash | exact | pass |
| H7 cost | seeds/steps/rays reported | pass |

## Known pitfalls

- **PD is stronger than local potential (0.85 vs 0.70).** The sparse open layout
  does not force obstacle-aware control; this is not yet a partial-observability
  discriminator.
- Obstacle repulsion can create local minima and slow or block approach.
- No sensor noise, delay, occlusion, or range dropouts.
- Local potential is a scripted controller, not a learned policy.
- Point-mass/holonomic dynamics; no attitude or contact.
- Not a benchmark; do not mix with factory scores.
- Do not tune obstacles, rays, gains, or seeds on test.

## Next

1. A sensing-dependent layout — see
   [`drone-blocked-waypoint.md`](drone-blocked-waypoint.md); 0168 separates
   target-only PD (0.05) from local potential (1.00).
2. A learned local policy on the blocked layout — 0169 BC/DAgger saturates at
   1.00/10.4665.
3. A harder layout and multi-drone coverage after the single-drone local task is
   stable.

## Version

`world.drone.local-waypoint.v1` / 0.1.0. Not a frozen benchmark.
