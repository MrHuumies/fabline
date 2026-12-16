# Task card — drone offset-gap waypoint

- **Task ID:** `world.drone.gap-waypoint.v1`
- **Version:** 0.1.0
- **Status:** spatial task audit positive (0170); limited-data BC 0.60 → DAgger
  1.00 (0171); selected for draft `drone-v0.1` scope (RFC 0051/ADR 0098); no
  benchmark freeze
- **World:** `drone` world #2 (2D point-mass)
- **Owner:** FABLINE
- **Date:** 2026-12-04
- **RFC:** [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0098-drone-benchmark-scope.md`](../decisions/0098-drone-benchmark-scope.md),
  [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md),
  [`0068-drone-blocked-waypoint.md`](../decisions/0068-drone-blocked-waypoint.md),
  [`0069-drone-gap-waypoint.md`](../decisions/0069-drone-gap-waypoint.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

A drone starts on the left side of a wall and must reach a target on the right.
The only opening is below the target line. Target-only control flies into the
wall; a 16-ray local range controller must find the gap and climb back to the
target.

## Contract

- 1 drone; 100×100 plane; dt 0.05; max 2,500 steps.
- Vertical wall at x=50 built from overlapping circles.
- Gap center 40, width 12; obstacle radius 3, spacing 5.
- Seeded start: `x ~ U(35, 45)`, `y ~ U(10, 25)`; target (82, 50).
- Local observation: 12-feature global state + 16 normalized range rays,
  sensor range 20.0 (28 features total).
- Action: continuous thrust vector in `[-1, 1]^2`, clipped.
- Dynamics: thrust acceleration, linear drag, battery drain, bounds, obstacle
  collision.
- Target radius: 1.0.
- Success: within target radius before max steps.
- Reward: distance improvement plus success bonus.
- Seeds: 110150–110169; one episode per seed.
- Layout: task-layer content; `DroneState` carries the wall obstacles.

## Baselines

| Baseline | Rule |
|---|---|
| hover | zero thrust |
| random | seeded uniform thrust |
| pd | target/velocity feedback, no obstacle model |
| local potential | target attraction + 16-ray obstacle repulsion |

## Results — 0170

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 53.54 |
| random | 0.0052 | 0.00 | 0.85 | 1290.5 | 52.80 |
| PD (target-only) | 1.6105 | 0.15 | 0.85 | 104.3 | 37.91 |
| **local potential** | **10.3715** | **1.00** | **0.00** | **425.6** | **0.99** |

## Gates

| Gate | Threshold | 0170 |
|---|---|---|
| H1 local success | local ≥0.80 | pass, 1.00 |
| H2 blind gap | local ≥ PD +0.50 | pass, +0.85 |
| H3 blind not trivial | PD ≤0.20 | pass, 0.15 |
| H4 local collision | local ≤0.20 | pass, 0.00 |
| H5 replay/hash | exact | pass |
| H6 cost | seeds/steps/rays reported | pass |

## Learned baselines

- **100-episode pilot:** BC 1.00 / 10.3715 / 435.8; DAgger 1.00 / 10.3715 /
  423.6, matching teacher 1.00 / 10.3715 / 425.6. The task is saturated for
  full-data imitation, so the pilot was not promoted.
- **5-episode experiment (0171):** BC 0.60 / 6.2240 / 1261.1; two DAgger
  rounds ×5 recover 1.00 / 10.3715 / 417.4. This is a positive data-efficiency
  result, not a new task difficulty. See
  [`experiments/0171-drone-gap-bc`](../experiments/0171-drone-gap-bc/summary.md).

## Known pitfalls

- **One fixed layout.** This is a spatial diagnostic, not a general
  obstacle-course or planning benchmark.
- **Target-only PD still succeeds on 0.15 of seeds.** The separation is clean
  but not absolute.
- **Full-data BC saturates.** The 5-episode budget (0171) is the data-efficiency
  challenge; limited-data BC is unstable, not a scaling law.
- **The layout is task-layer content.** Replay needs seed + actions + gap
  metadata; the canonical state carries the wall.
- No sensor noise, delay, occlusion, or range dropouts.
- Point-mass/holonomic dynamics; no attitude or contact.
- Not a benchmark; do not mix with factory scores.
- Do not tune the wall, gap, starts, target, rays, gains, or seeds on test.

## Next

1. A target-search variant — see
   [`drone-target-search.md`](drone-target-search.md); 0172 hides the target
   beyond 30 units.
2. A randomized/multi-target search or robustness/OOD variant next.
3. Multi-drone coverage/communication later.

## Version

`world.drone.gap-waypoint.v1` / 0.1.0. Not a frozen benchmark.
