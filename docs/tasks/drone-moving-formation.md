# Task card — drone four-drone moving-formation convoy

- **Task ID:** `world.drone.moving-formation.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0231) + shared local-view BC/DAgger
  baseline positive with neutral phase-aware ablation (0232); moving-slot
  formation teacher and shared 17-feature local DAgger both 1.00 task/world
  success / 0 collisions / 0 violations (local DAgger min sep 9.90, score
  10.2617); local BC fails (0.00 success, 0.80 collisions); 20-feature
  phase-aware ablation also 1.00 but adds no meaningful gain; independent PD
  collides 1.00/dies; generic avoidance fails; hover/random fail; all 12 gates
  pass (0232; 9 gates 0231); no benchmark freeze; frozen `drone-v0.1` untouched
- **World:** `drone` world #2 (2D point-mass, 4 drones, moving targets, opt-in
  collision)
- **Owner:** FABLINE
- **Date:** 2026-12-20
- **RFC:** [`0048-drone-moving-targets.md`](../rfcs/0048-drone-moving-targets.md),
  [`0050-drone-collision.md`](../rfcs/0050-drone-collision.md),
  [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0116-drone-moving-formation-local-bc.md`](../decisions/0116-drone-moving-formation-local-bc.md),
  [`0115-drone-moving-formation.md`](../decisions/0115-drone-moving-formation.md),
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
| local_bc | shared 17-feature per-drone local view (sensor range 60), 64×64 MLP BC on 20 moving-teacher episodes |
| local_dagger | same local view/MLP with 2 × 20 DAgger rounds on canonical-collision task |
| phase_bc | 20-feature ablation: 17 local + normalized tick + moving target-center offset x/y, same BC budget |
| phase_dagger | same 20-feature view/MLP with 2 × 20 DAgger rounds |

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

## Results — 0232

| Policy | Score | Task success | World success | Collisions | Violations | Formation viol | Corridor viol | Min min sep | Peak form rad | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.0758 | 0.00 | 0.00 | 1.00 | 0.25 | 0.25 | 0.00 | 0.42 | 11.16 | 92.5 |
| moving_teacher | 10.2616 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.12 | 10.05 | 374.8 |
| hover | -0.2335 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.13 | 8.99 | 1500.0 |
| random | -0.2261 | 0.00 | 0.00 | 0.30 | 1.00 | 1.00 | 0.85 | 0.82 | 50.14 | 1500.0 |
| local BC | 0.0112 | 0.00 | 0.00 | 0.80 | 1.00 | 1.00 | 1.00 | 0.04 | 76.24 | 1494.8 |
| local DAgger | **10.2617** | **1.00** | **1.00** | **0.00** | **0.00** | **0.00** | **0.00** | 9.90 | 10.53 | 376.4 |
| phase BC | -0.0798 | 0.00 | 0.00 | 0.90 | 1.00 | 1.00 | 1.00 | 0.00 | 76.48 | 1365.5 |
| phase DAgger | 10.2615 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.00 | 10.39 | 373.9 |

Formal fresh seeds 510150–510169; 160 episodes (20 seeds × 8 policies); rows
local 30,000 → 176,500, phase 30,000 → 171,316; training/eval 216.9 s. Local
DAgger mean min separation 10.9642, mean max formation radius 9.248, mean final
distance 0.7931 vs teacher 11.337 / 8.9616 / 0.8092. Replay exact: seed 510150,
377 actions, hash
`dafd04679b0e22763f4d75210878e2c5f0184aaf909588501a0d0a52f2bc7ecb`.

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

### 0232 shared local-view and phase-aware baseline gates

| Gate | Threshold | 0232 |
|---|---|---|
| H1 teacher robust | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 10.12 |
| H2 independent fails | task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 local BC weak | local BC task success ≤0.20 | pass, 0.00 |
| H4 local DAgger success | task ≥0.80, world ≥0.80 | pass, 1.00 / 1.00 |
| H5 local DAgger constraints | formation ≤0.05, corridor ≤0.05 | pass, 0.00 / 0.00 |
| H6 local DAgger collision | collisions ≤0.05 | pass, 0.00 |
| H7 local DAgger separation | min min sep ≥4 | pass, 9.90 |
| H8 local DAgger over BC | task ≥ local BC +0.40 | pass, 1.00 vs 0.00 |
| H9 local DAgger near teacher | score ≥0.85 × teacher | pass, 10.2617 vs 10.2616 |
| H10 phase ablation valid | phase DAgger task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | pass, 1.00 / 0.00 / 0.00 / 0.00 |
| H11 replay/hash | exact | pass |
| H12 cost | rows/episodes/rounds/seconds reported | pass |

## Known pitfalls

- **Moving targets use existing RFC 0048 velocities.** No new canonical state;
  targets translate at `(0.6, 0)` and task success ends the episode on
  interception.
- **Generic separation-aware avoidance fails the formation task.** It collides
  0.85 and violates formation/corridor constraints 1.00 (peak formation radius
  23.13); do not confuse avoidance with moving-formation control.
- **Hover score is negative** because targets recede over the horizon; task
  success remains 0.00.
- **Learned baseline exists; phase-aware features are neutral.** Shared
  17-feature local DAgger reaches teacher parity (1.00 / 0 collisions / 0
  violations / min sep 9.90 / score 10.2617), while local BC fails (0.00
  success / 0.80 collisions). The 20-feature phase-aware ablation also reaches
  1.00 but its tiny formal differences are mixed (min sep 10.00 vs 9.90, peak
  10.39 vs 10.53, steps 373.9 vs 376.4, score 10.2615 vs 10.2617) and its pilot
  was weaker (0.95 success / 0.05 collisions); do not claim a feature gain.
- **Moving-formation robustness is open.** Geometry/target-velocity shifts,
  observation noise, and actuation delay for this task require fresh
  pre-registrations; do not tune on the formal seeds.
- **One seed family, one target velocity, one collision radius.** Pilot and
  formal seeds are documented; do not tune geometry, velocity, limits, gains,
  rotation steps, or formal seeds on test.
- **Frozen `drone-v0.1` is untouched.** This task is outside the frozen
  benchmark and requires a future benchmark version for inclusion.
- Not a benchmark; do not mix with factory scores.

## Next

1. Moving-formation geometry/target-velocity robustness, observation-noise, or
   actuation-delay sweeps only with a new pre-registration.
2. Future benchmark version (`drone-v0.2`) if promoted; do not modify frozen
   `drone-v0.1`.

## Version

`world.drone.moving-formation.v1` / 0.1.0. Not a frozen benchmark.
