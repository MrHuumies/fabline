# Task card — drone global waypoint control

- **Task ID:** `world.drone.waypoint.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0165); BC/DAgger positive (0166); no frozen
  benchmark
- **World:** `drone` world #2 (2D point-mass)
- **Owner:** FABLINE
- **Date:** 2026-12-04
- **RFC:** [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

A drone must fly to a target waypoint using continuous 2D thrust. The task tests
continuous control, physics, and replay before adding obstacles, partial
observability, or multiple agents.

## Contract

- 1 drone; 100×100 plane; dt 0.05; max 1,000 steps.
- Observation: global vector: tick/score, position, velocity, battery, alive,
  target offset, wind.
- Action: continuous thrust vector in `[-1, 1]^2`, clipped.
- Dynamics: thrust acceleration, linear drag, battery drain, bounds.
- Target radius: 1.0.
- Success: within target radius before max steps.
- Reward: distance improvement plus success bonus.
- Seeds: 110150–110169; one episode per seed.

## Baselines

| Baseline | Rule |
|---|---|
| hover | zero thrust |
| random | seeded uniform thrust |
| pd | `kp=0.1`, `kd=0.5` target/velocity feedback |

## Results — 0165

| Policy | Score | Success | Steps | Final distance |
|---|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 1000.0 | 44.90 |
| random | -0.0666 | 0.00 | 1000.0 | 54.33 |
| **PD** | **10.3105** | **1.00** | **364.6** | **1.00** |

## Gates

| Gate | Threshold | 0165 |
|---|---|---|
| H1 scripted success | PD ≥0.60 | pass, 1.00 |
| H2 scripted gap | PD ≥ random +0.50 | pass, +1.00 |
| H3 random not trivial | random ≤0.20 | pass, 0.00 |
| H4 replay/hash | exact | pass |
| H5 cost | seeds/steps reported | pass |

## Learned baseline (0166)

BC 64×64: 0.90 success / 9.2723 score / 428.2 steps. Two DAgger rounds: 1.00 /
10.31046 / 366.1 steps, equal to PD 1.00 / 10.31046 / 364.6; replay exact. All
seven gates pass. The learned baseline saturates the task; the local sensor
scaffold is now 0167. See
[`experiments/0166-drone-bc`](../experiments/0166-drone-bc/summary.md).

## Known pitfalls

- No obstacles or wind; this is the simplest waypoint task.
- PD is a scripted ceiling; BC/DAgger now matches it, so the task is a baseline,
  not a challenge.
- Battery can end the episode; report `alive`.
- Point-mass/holonomic dynamics; no attitude or contact.
- Not a benchmark; do not mix with factory scores.
- Do not tune PD gains or seeds on test.

## Next

1. Local range/bearing sensors and obstacles — see
   [`drone-local-waypoint.md`](drone-local-waypoint.md); the first audit passes
   its gates but is not yet a sensing discriminator.
2. A sensing-dependent obstacle layout — see
   [`drone-blocked-waypoint.md`](drone-blocked-waypoint.md); 0168 separates
   target-only PD (0.05) from local potential (1.00).
3. Multi-drone coverage/communication after the single-drone local task is
   stable.

## Version

`world.drone.waypoint.v1` / 0.1.0. Not a frozen benchmark.
