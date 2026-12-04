# Task card — drone target search

- **Task ID:** `world.drone.target-search.v1`
- **Version:** 0.1.0
- **Status:** partial-observation task audit positive (0172); BC pilot disclosed
  but not promoted; no benchmark freeze
- **World:** `drone` world #2 (2D point-mass)
- **Owner:** FABLINE
- **Date:** 2026-12-04
- **RFC:** [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md),
  [`0069-drone-gap-waypoint.md`](../decisions/0069-drone-gap-waypoint.md),
  [`0070-drone-target-search.md`](../decisions/0070-drone-target-search.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

A drone must pass through an offset gap to reach a target. The target offset is
hidden until the drone is within a limited beacon range. The policy must search
toward a virtual point, follow the wall, and switch to the target when it
appears.

## Contract

- 1 drone; 100×100 plane; dt 0.05; max 2,500 steps.
- Offset-gap wall: x=50, gap center 40, width 12.
- Seeded start: `x ~ U(35, 45)`, `y ~ U(10, 25)`; target (82, 50).
- **Target offset is zeroed when target range >30.**
- Local observation: 28 features; the two target-offset features are zero when
  hidden.
- Action: continuous thrust vector in `[-1, 1]^2`, clipped.
- Search policy: target attraction when visible; otherwise virtual target
  `(100, 50)`; ray repulsion strength 4.0.
- Success: within target radius before max steps.
- Seeds: 110150–110169; one episode per seed.
- Layout and beacon: task-layer content; `DroneState` carries the target.

## Baselines

| Baseline | Rule |
|---|---|
| hover | zero thrust |
| random | seeded uniform thrust |
| pd_privileged | target/velocity feedback with global target (privileged) |
| search | target if visible, else virtual target + ray repulsion |

## Results — 0172

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 53.54 |
| random | 0.0052 | 0.00 | 0.85 | 1290.5 | 52.80 |
| PD (privileged) | 1.6105 | 0.15 | 0.85 | 104.3 | 37.91 |
| **search** | **10.3715** | **1.00** | **0.00** | **414.1** | **1.00** |

Target hidden at reset: **20/20** seeds.

## Gates

| Gate | Threshold | 0172 |
|---|---|---|
| H1 search success | search ≥0.80 | pass, 1.00 |
| H2 search gap | search ≥ random +0.50 | pass, +1.00 |
| H3 random not trivial | random ≤0.20 | pass, 0.00 |
| H4 target hidden at reset | 100% | pass, 1.00 |
| H5 replay/hash | exact | pass |
| H6 cost | seeds/steps/rays reported | pass |

## Learned pilot (disclosed, not promoted)

- 100 teacher episodes: BC 1.00 / 10.3715 / 520.2; DAgger 1.00 / 10.3715.
- 5 teacher episodes: BC 0.70 / 7.3315 / 1018.6; two DAgger rounds ×5 recover
  1.00 / 10.3715.
- Full-data BC saturates, and the limited-data result overlaps 0171, so no
  separate method experiment was promoted.

## Known pitfalls

- **Target hiding is observation-only.** The canonical state still has the
  target; do not move target state out of the world.
- **Privileged PD is not observation-limited.** It is a comparison baseline.
- **The search policy uses a fixed virtual target.** This is one layout, not a
  general search benchmark.
- **BC saturates with full data.** The 5-episode result is data efficiency, not
  a new challenge.
- No sensor noise, delay, occlusion, or range dropouts.
- Not a benchmark; do not mix with factory scores.
- Do not tune beacon range, virtual target, wall/gap, rays, gains, or seeds on
  test.

## Next

1. Randomized-target search — see
   [`drone-random-search.md`](drone-random-search.md); 0173 sweep 1.00,
   BC 0.05 → DAgger 1.00 (0174).
2. A frame-stack/recurrent or robustness/OOD variant next.
3. Multi-drone coverage/communication later.

## Version

`world.drone.target-search.v1` / 0.1.0. Not a frozen benchmark.
