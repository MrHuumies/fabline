# Task card — drone four-drone moving-formation convoy

- **Task ID:** `world.drone.moving-formation.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0231); moving-slot formation teacher
  succeeds with zero collisions/violations; independent PD collides/dies;
  generic separation-aware avoidance fails formation/corridor constraints;
  hover/random fail; all 9 gates pass; no learned baseline yet; no benchmark
  freeze; frozen `drone-v0.1` untouched
- **World:** `drone` world #2 (2D point-mass, 4 drones, moving targets, opt-in
  collision)
- **Owner:** FABLINE
- **Date:** 2026-12-19
- **RFC:** [`0048-drone-moving-targets.md`](../rfcs/0048-drone-moving-targets.md),
  [`0050-drone-collision.md`](../rfcs/0050-drone-collision.md),
  [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0115-drone-moving-formation.md`](../decisions/0115-drone-moving-formation.md),
  [`0108-drone-formation-convoy.md`](../decisions/0108-drone-formation-convoy.md),
  [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

Four drones start in a seeded diamond/cross formation on the left side of a
horizontal corridor and must intercept and swap into antipodal slots around a
right-side target formation that translates along the corridor at constant
velocity. Independent PD drives the drones through each other and collides;
generic separation-aware avoidance spreads out and breaks the formation and
corridor constraints; a moving-slot formation teacher rotates/translates the
formation toward the moving target center with velocity feedforward and keeps
zero collisions/violations.

## Contract

- 4 drones; 100×100 plane; no obstacles; max 1,500 steps; target radius 1.0;
  canonical `drone_collision_radius=1.0`; existing `DroneState.target_velocities`
  carries moving targets (RFC 0048); no new canonical state.
- Seeded state: lane center `y ~ U(40,60)`; formation radius `~ U(7,9)`;
  base angle `{0, π/4}`; start center `(24, lane_y)`, target center initially
  `(60, lane_y)` with constant target velocity `(0.6, 0)` world units/s;
  targets are antipodal slots around the moving target center; formal seeds
  490150–490169.
- Task-layer constraints checked every tick including reset:
  - formation radius (max distance of any drone to formation centroid) ≤11.0;
  - every drone within corridor band `|y-lane_y|≤20.0`.
- Task success = world success (all four alive and within target radius of the
  moving targets) and no formation/corridor violation; report separate
  formation/corridor violation rates, min pairwise separation, peak formation
  radius, steps, score, final distance.
- Policies: independent PD, generic separation-aware PD (`kp=0.2`, `kd=0.5`,
  avoid radius 25, repulsion 4.0, side gain 4.0, settle radius 5.0),
  moving-slot formation teacher (`MovingFormationTeacher`, 420-step smoothstep
  rotation/translation with target-velocity feedforward), hover, per-seed
  random.
- Replay metadata records target velocity, centers, collision radius,
  formation/corridor limits, gains, rotation steps; canonical replay hash must
  match.

## Baselines

| Policy | Rule |
|---|---|
| independent | PD (`kp=0.2`, `kd=0.5`) to own moving target; no mutual avoidance/formation tracking |
| separation_aware | same PD + radial repulsion and right-hand side force within avoid radius 25, settle radius 5; no formation tracking |
| moving_teacher | smoothstep rotating/translating formation toward current moving target center with target-velocity feedforward; same PD gains |
| hover | zero action |
| random | per-seed uniform random actions in [-1, 1] |

## Results — 0231

| Policy | Score | Task success | World success | Collisions | Violations | Formation viol | Corridor viol | Min min sep | Peak form rad | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.0621 | 0.00 | 0.00 | 1.00 | 0.10 | 0.10 | 0.00 | 0.35 | 11.26 | 76.1 |
| separation_aware | 0.2240 | 0.00 | 0.00 | 0.85 | 1.00 | 1.00 | 1.00 | 0.002 | 23.13 | 1461.8 |
| moving_teacher | **10.2617** | **1.00** | **1.00** | **0.00** | **0.00** | **0.00** | **0.00** | 9.94 | 9.88 | 374.9 |
| hover | -0.2350 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.95 | 8.84 | 1500.0 |
| random | -0.2310 | 0.00 | 0.00 | 0.25 | 1.00 | 1.00 | 0.75 | 0.31 | 60.44 | 1500.0 |

Formal fresh seeds 490150–490169; 100 episodes (20 seeds × 5 policies);
moving teacher mean min separation 11.20, mean max formation radius 8.85, mean
final distance 0.7979. Replay exact: seed 490150, 375 actions, hash
`c8dec4e3c736961ac73a2395c4c7302456ab0a80b638c3b75784922962f69d97`.

Pilot validation seeds 480150–480169 showed the same pattern (teacher 1.00 / 0
collisions / 0 violations; independent collisions 1.00; separation_aware 0.00
task / 1.00 violations; hover/random 0.00).

## Gates

| Gate | Threshold | 0231 |
|---|---|---|
| H1 collision active | independent collisions ≥0.80, success ≤0.20 | pass, 1.00 / 0.00 |
| H2 teacher success | task ≥0.80, world ≥0.80, collisions ≤0.05 | pass, 1.00 / 1.00 / 0.00 |
| H3 teacher constraints | formation/corridor violations ≤0.05 | pass, 0.00 / 0.00 |
| H4 teacher gap | teacher ≥ independent +0.60 | pass, +1.00 |
| H5 hover/random fail | both task success ≤0.20 | pass, 0.00 / 0.00 |
| H6 teacher separation margin | min min sep ≥4 × collision radius | pass, 9.94 |
| H7 avoidance fails task | separation_aware task ≤0.20, violations ≥0.80 | pass, 0.00 / 1.00 |
| H8 replay/hash | exact | pass |
| H9 cost | seeds/steps/velocity/radius/policies reported | pass |

## Known pitfalls

- **Moving targets use existing RFC 0048 velocities.** No new canonical state;
  targets translate at `(0.6, 0)` and task success ends the episode on
  interception.
- **Generic separation-aware avoidance fails the formation task.** It collides
  0.85 and violates formation/corridor constraints 1.00 (peak formation radius
  23.13); do not confuse avoidance with moving-formation control.
- **Hover score is negative** because targets recede over the horizon; task
  success remains 0.00.
- **No learned moving-formation baseline yet.** A future shared local/phase or
  moving-target-aware BC/DAgger baseline requires a new pre-registration.
- **One seed family, one target velocity, one collision radius.** Pilot and
  formal seeds are documented; do not tune geometry, velocity, limits, gains,
  rotation steps, or formal seeds on test.
- **Frozen `drone-v0.1` is untouched.** This task is outside the frozen
  benchmark and requires a future benchmark version for inclusion.
- Not a benchmark; do not mix with factory scores.

## Next

1. Pre-register a learned moving-formation baseline (shared local/phase or
   moving-target-aware BC/DAgger) on fresh seeds.
2. Target-velocity/geometry robustness sweep only with a new pre-registration.
3. Future benchmark version (`drone-v0.2`) if promoted; do not modify frozen
   `drone-v0.1`.

## Version

`world.drone.moving-formation.v1` / 0.1.0. Not a frozen benchmark.
