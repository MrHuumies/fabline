# Task card — drone four-drone moving-formation convoy

- **Task ID:** `world.drone.moving-formation.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0231) + shared local-view BC/DAgger
  baseline positive with neutral phase-aware ablation (0232) + robustness
  audit mixed/negative (0233; H5–H8 fail, 7/11 gates pass) + geometry and
  target-velocity coverage DAgger positive (0234; all 13 gates pass) +
  local observation-noise robustness mixed (0235; H5/H7/H8 fail, 7/10 gates
  pass) + moving-formation actuation-delay sweep mixed (0236; H6 fails, 8/9
  gates pass) + delay-augmented DAgger positive (0237; all 12 gates pass) +
  moving-formation wind robustness mixed (0238; H3/H9 fail, 10/12 gates pass) +
  velocity-aware observation extrapolation negative (0239; H7/H8 fail, 8/10
  gates pass) + extrapolation-velocity coverage DAgger positive (0240; all 12
  gates pass) + noise-augmented extrapolation-velocity coverage DAgger mixed
  (0241; H5/H7/H8 fail, 8/11 gates pass) + offline recovery-flight-log control
  positive (0243; all 10 gates pass) + offline recovery-flight-log velocity
  coverage mixed (0244; H5/H6 fail, 8/10 gates pass) + 2×-budget offline
  recovery-flight-log velocity coverage mixed (0245; H5/H6 fail, 8/10 gates
  pass) + reverse-weighted offline recovery velocity coverage negative/mixed
  (0246; H5/H6 fail, 8/10 gates pass);
  moving teacher and shared 17-feature local DAgger both 1.00 task/world
  success / 0 collisions / 0 violations on default (local DAgger min sep 9.90,
  score 10.2617); local BC fails (0.00 success, 0.80 collisions); phase-aware
  ablation also 1.00 but adds no meaningful gain; independent PD collides
  1.00/dies; generic avoidance fails; hover/random fail; all 12 gates pass
  (0232; 9 gates 0231); robustness 0233 default-only DAgger preserves
  default/small-formation/slow-target (1.00) but degrades on lane, travel,
  large-formation, and fast/reverse/vertical target shifts (mean DAgger 0.4091
  vs mean BC 0.0000; teacher 1.00 all variants); coverage 0234 recovers to
  mean coverage 0.9967 (14/15 variants 1.00, large_formation 0.95/0.05
  formation violation, 0 collisions) vs control 0.4733 and coverage BC 0.0233,
  with all four held-out variants 1.00; noise 0235 clean DAgger 1.00 at noise
  0–0.02/0.10, 0.95 at 0.05, 0.50 at 0.20; noisy DAgger 0.75–0.80 but 0.15
  collisions/0.10 violations all levels; noisy BC 0.40–0.70 with violations up
  to 0.60; teacher 1.00/0 collisions/0 violations; H1–H4/H6/H9/H10 pass,
  H5/H7/H8 fail; delay 0236 teacher 1.00/0/0 through delay 20, 0.95/0.05
  formation violations at 25, collapses at 30; local DAgger 0.95 at 0–3
  (0.05 collisions), 1.00 at 5, 0.95 at 8–10, 0.85 at 12, 0.75 at 15, 0.65 at
  20 (0.30 formation violations, peak 11.69), fails at 25–30; local BC 0.00
  (0.05 at delay 0) with collisions 0.40–0.85; independent 0.00/collisions
  1.00, hover/random 0.00; H6 fails, 8/9 gates pass; delay coverage 0237
  delayed DAgger 1.00 task/world / 0 collisions / 0 violations at every delay
  0–20 including held-out {1,3,5,10,15} (min sep 9.62–10.00, peak 9.97–10.39);
  robust mean 1.00 vs control 0.905 vs delayed BC 0.46; high-delay mean 1.00
  vs control 0.80; fails 25–30; all 12 gates pass; wind 0238 wind-augmented
  DAgger 1.00 task/world / 0 collisions / 0 violations on all nine variants
  (five x-axis training winds + four held-out y/diagonal winds; min sep
  8.53–9.62, peak 9.80–10.54); control all mean 0.7444 / nonzero 0.7250;
  wind BC mean 0.0222; H3 default control fails (0.90/0.10 collisions) and H9
  nonzero improvement fails (1.00 vs 0.725 + 0.30); 10/12 gates pass;
  velocity-aware 19-feature DAgger vs local 17-feature on four unseen-velocity
  extrapolations both mean 0.6125 (H7/H8 fail; 8/10 gates); extrapolation-
  velocity coverage 0240 adds those four velocities to the 11-variant coverage
  set (15 variants, 75 teacher + 2×75 DAgger) and reaches 1.00 task/world /
  0 collisions / 0 violation on all nine evaluated variants including four
  fresh held-out velocities (min sep ≥6.94, peak ≤10.57), vs control
  extrapolation mean 0.6625 and coverage BC 0.0333; all 12 gates pass;
  noise-augmented extrapolation-velocity coverage 0241 (15 variants × noise
  `{0,0.05,0.1,0.2}`, 60 teacher + 2×60 DAgger) lifts high-noise mean success
  from 0.00 control to 0.88 (+0.88) and keeps default/fast at 1.00 across all
  four levels, but vertical/reverse/slow held-out variants retain formation
  violations/collisions (vertical 0.30–0.45, reverse 0.15–0.20 plus noise-0.2
  collision 0.10/min sep 0.85, slow 0.05–0.15) and zero-noise mean regresses
  to 0.84 vs control 0.99; noisy BC high-noise mean 0.12; H5/H7/H8 fail (8/11
  gates); offline recovery-flight-log control 0243 logs clean teacher labels
  on states reached under action perturbations `{0,0.5,1.0,1.5}` (30 episodes,
  63,736 rows, zero online student queries) and reaches 1.00 task/world / 0
  collisions / 0 violations / min sep 9.45 / score 10.2619 vs teacher 10.2618,
  while clean 30-episode log BC is 0.00 (0.85 collisions) and row-matched
  43-episode clean BC is 0.35 (0.65 collisions); all 10 gates pass; offline
  recovery-flight-log velocity coverage 0244 (75 recovery episodes cycling 15
  variants × action perturbations {0,0.5,1.0,1.5}, 167,012 rows, zero online
  student queries) lifts 9-variant mean success from 0.0222 clean / 0.0000
  matched to 0.5333 (extrap 0.6000, held-out 0.3625) and default to 0.95, but
  hard held-out variants remain unsafe (`heldout_fast` 0.15/0.85 collisions,
  `heldout_vertical` 0.45 task/1.00 world with 0.25 formation+0.50 corridor,
  `heldout_reverse` 0.05/0.20 collisions/0.50 formation; default 0.05
  collisions); H5/H6 fail (8/10 gates); 2×-budget offline recovery coverage
  0245 (150 recovery episodes, 334,704 rows, zero online student queries)
  lifts mean success to 0.9000 (clean 0.0111, matched 0.0000; extrap 0.8875,
  held-out 0.8875), six variants 1.00, held-out vertical 0.95 with 0.05
  corridor violation, reverse 0.55 (0.05 collision/0.05 formation, min sep
  0.96) and 0.60 (timeouts, min sep 1.09); H5/H6 fail (8/10 gates); reverse-
  weighted 0246 (150 recovery episodes, 19-entry schedule weighting
  reverse_target and extrap_reverse_fast 3× each, 327,848 rows) drops mean
  success to 0.6111 (below uniform 0.9000): fast/vertical 0.60,
  extrap_reverse_fast 0.10 (0.90 collisions), heldout_reverse 0.00 (1.00
  collisions), only default/very-slow/slow-mid 1.00, clean/matched 0.0000;
  H5/H6 fail (8/10 gates); no benchmark freeze; frozen `drone-v0.1` untouched
- **Benchmark scope:** selected for frozen `drone-v0.2` (RFC 0054/ADR 0133/0134; frozen 2026-12-25, tag `drone-v0.2`; formal fresh block passes 9/9 gates)
- **World:** `drone` world #2 (2D point-mass, 4 drones, moving targets, opt-in
  collision)
- **Owner:** FABLINE
- **Date:** 2026-12-21
- **RFC:** [`0048-drone-moving-targets.md`](../rfcs/0048-drone-moving-targets.md),
  [`0050-drone-collision.md`](../rfcs/0050-drone-collision.md),
  [`0052-drone-local-observation-noise.md`](../rfcs/0052-drone-local-observation-noise.md),
  [`0053-drone-actuation-delay.md`](../rfcs/0053-drone-actuation-delay.md),
  [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0130-drone-moving-formation-flight-log-coverage-reverse.md`](../decisions/0130-drone-moving-formation-flight-log-coverage-reverse.md),
  [`0129-drone-moving-formation-flight-log-coverage-scale.md`](../decisions/0129-drone-moving-formation-flight-log-coverage-scale.md),
  [`0128-drone-moving-formation-flight-log-coverage.md`](../decisions/0128-drone-moving-formation-flight-log-coverage.md),
  [`0127-drone-moving-formation-flight-log.md`](../decisions/0127-drone-moving-formation-flight-log.md),
  [`0125-drone-moving-formation-noise-coverage.md`](../decisions/0125-drone-moving-formation-noise-coverage.md),
  [`0124-drone-moving-formation-velocity-coverage.md`](../decisions/0124-drone-moving-formation-velocity-coverage.md),
  [`0123-drone-moving-formation-velocity.md`](../decisions/0123-drone-moving-formation-velocity.md),
  [`0122-drone-moving-formation-wind.md`](../decisions/0122-drone-moving-formation-wind.md),
  [`0121-drone-moving-formation-delay-coverage.md`](../decisions/0121-drone-moving-formation-delay-coverage.md),
  [`0120-drone-moving-formation-delay.md`](../decisions/0120-drone-moving-formation-delay.md),
  [`0119-drone-moving-formation-noise.md`](../decisions/0119-drone-moving-formation-noise.md),
  [`0118-drone-moving-formation-coverage.md`](../decisions/0118-drone-moving-formation-coverage.md),
  [`0117-drone-moving-formation-robustness.md`](../decisions/0117-drone-moving-formation-robustness.md),
  [`0116-drone-moving-formation-local-bc.md`](../decisions/0116-drone-moving-formation-local-bc.md),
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

## Results — 0233 geometry and target-velocity robustness

One default 17-feature local DAgger policy evaluated across eleven fixed
variants on fresh seeds 530150–530169 (20 seeds × 11 variants × 4 policies;
rows teacher 30,000 / DAgger 176,500; training/eval 642.2 s):

| Variant | Teacher | Local BC | Local DAgger | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak form rad | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | 1.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.68 | 10.54 | 377.1 | 10.2619 |
| low_lane | 1.00 | 0.00 | 0.15 | 0.15 | 0.85 | 0.00 | 0.00 | 0.00 | 0.94 | 10.89 | 1250.4 | 1.7532 |
| high_lane | 1.00 | 0.00 | 0.70 | 0.70 | 0.30 | 0.00 | 0.00 | 0.00 | 0.96 | 10.57 | 1016.7 | 7.2604 |
| wide_travel | 1.00 | 0.00 | 0.00 | 0.15 | 0.85 | 1.00 | 1.00 | 0.00 | 0.95 | 16.28 | 1206.0 | 1.8297 |
| far_travel | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 0.00 | 0.94 | 22.94 | 1180.3 | 0.3837 |
| small_formation | 1.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 4.76 | 6.98 | 382.0 | 10.2551 |
| large_formation | 1.00 | 0.00 | 0.65 | 0.65 | 0.35 | 0.15 | 0.15 | 0.00 | 0.94 | 11.47 | 745.0 | 6.7607 |
| slow_target | 1.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.23 | 10.26 | 949.3 | 10.2626 |
| fast_target | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.40 | 0.40 | 0.00 | 0.88 | 21.78 | 952.0 | 0.2015 |
| reverse_target | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 7.16 | 10.63 | 1500.0 | 0.2413 |
| vertical_target | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 | 8.75 | 10.49 | 1500.0 | 0.2592 |

Variants: `low_lane` lane 20–30; `high_lane` 70–80; `wide_travel` centers
18/66; `far_travel` 14/70; `small_formation` radius 4.5–6.0;
`large_formation` 8.5–9.5; target velocity `(0.3,0)`, `(1.2,0)`, `(-0.6,0)`,
`(0,0.3)`. Independent PD fails all variants (0.00 / collisions 1.00); teacher
1.00 / 0 collisions / 0 violations all; mean local BC 0.0000, mean local
DAgger 0.4091. Replay exact: local DAgger default seed 530150, 378 actions,
hash
`c021af558019d92d89d4445bf2c409d6fba0719d87ca2b05cc8d6daee01992f2`.
Mixed/negative: H5–H8 fail; H1–H4 and H9–H11 pass (7/11 gates); no retuning.

## Results — 0234 geometry and target-velocity coverage DAgger

Control: default-only 20 teacher + 2 × 20 DAgger episodes (rows 30,000 →
176,500). Coverage: 66 teacher + 2 × 66 DAgger episodes cycling across all 11
0233 training variants, 6 episodes/variant/round (rows 98,844 → 442,260). Both
use the shared 17-feature local view, sensor range 60, 64×64 MLP max_iter 300.
Evaluated on 15 variants × fresh seeds 550150–550169 (20 seeds × 5 policies;
training/eval 893.4 s):

| Variant | Split | Control | Coverage BC | Coverage | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak form rad | Steps | Score |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | train | 0.95 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.90 | 10.28 | 392.9 | 10.2611 |
| low_lane | train | 0.30 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.90 | 10.25 | 445.2 | 10.2619 |
| high_lane | train | 0.75 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.75 | 10.44 | 377.8 | 10.2613 |
| wide_travel | train | 0.00 | 0.05 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.91 | 10.01 | 385.6 | 10.3429 |
| far_travel | train | 0.00 | 0.25 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.64 | 9.83 | 439.5 | 10.3983 |
| small_formation | train | 1.00 | 0.05 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 5.80 | 7.07 | 373.4 | 10.2552 |
| large_formation | train | 0.70 | 0.00 | **0.95** | 1.00 | 0.00 | 0.05 | 0.05 | 0.00 | 11.87 | 11.01 | 480.8 | 10.2661 |
| slow_target | train | 1.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.88 | 10.35 | 403.8 | 10.2612 |
| fast_target | train | 0.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.93 | 10.07 | 379.6 | 10.2613 |
| reverse_target | train | 0.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.78 | 10.32 | 437.5 | 10.2621 |
| vertical_target | train | 0.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.89 | 10.36 | 483.4 | 10.2627 |
| heldout_mid_lane | heldout | 0.75 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.91 | 10.26 | 413.4 | 10.2614 |
| heldout_medium_target | heldout | 0.70 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.91 | 10.22 | 382.5 | 10.2611 |
| heldout_diagonal_target | heldout | 0.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.91 | 10.36 | 483.4 | 10.2626 |
| heldout_low_lane_slow | heldout | 0.95 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.88 | 10.29 | 469.3 | 10.2623 |

Held-out definitions: `heldout_mid_lane` lane 30–40; `heldout_medium_target`
velocity `(0.8,0)`; `heldout_diagonal_target` `(0.6,0.3)`;
`heldout_low_lane_slow` lane 20–30 + `(0.3,0)`. Teacher 1.00 / 0 collisions / 0
violations on all 15; independent PD 0.00 / collisions 1.00 all; coverage mean
0.9967 vs control 0.4733 vs coverage BC 0.0233; eight 0233-failing variants
coverage mean 0.99375 vs control 0.21875 (+0.775). Replay exact: coverage
DAgger default seed 550150, 375 actions, hash
`b2e1918d79469e2aeae774acc751b3710a2e5d43279ec6deab2e39dd98d5caa5`.
All 13 gates pass; positive; no retuning.

## Results — 0235 local observation-noise robustness

RFC 0052 noise levels `{0, 0.02, 0.05, 0.1, 0.2}` on fresh seeds
570150–570169 (20 seeds × 5 levels). Clean control 20 teacher + 2 × 20 DAgger
episodes; noise-augmented 48 teacher + 2 × 48 DAgger episodes cycling
`{0.0, 0.05, 0.1, 0.2}`; same 17-feature local view, sensor range 60, 64×64
MLP max_iter 300. Rows clean 30,000 → 176,500; noisy 71,976 → 449,700;
training/eval 547.3 s.

| Noise | Clean BC | Clean DAgger | Noisy BC | Noisy DAgger |
|---:|---:|---:|---:|---:|
| 0.00 | 0.00 | **1.00** | **0.65** | 0.75 |
| 0.02 | 0.00 | **1.00** | **0.70** | 0.75 |
| 0.05 | 0.00 | **0.95** | **0.70** | 0.75 |
| 0.10 | 0.00 | **1.00** | **0.60** | 0.75 |
| 0.20 | 0.00 | **0.50** | **0.40** | **0.80** |

Clean DAgger at noise 0.2: world 0.80, collisions 0.20, violations 0.45
formation / 0.00 corridor, min sep 0.91, peak formation radius 32.30. Noisy BC
across levels: collisions 0.20/0.20/0.10/0.10/0.30, violations
0.35/0.30/0.30/0.40/0.60, min sep 0.19/0.04/0.28/0.14/0.08, peak
68.85/66.66/66.59/67.74/67.30. Noisy DAgger across levels: world 0.85 all,
collisions 0.15 all, violations 0.10 all (formation 0.10, corridor 0.00), min
sep 0.94–0.98, peak 11.48–11.60, score 8.7593. Teacher 1.00 / 0 collisions / 0
violations / min sep 9.94; independent 0.00 / collisions 1.00 / violations
0.40. Replay exact: noisy DAgger noise 0.2 seed 570150, 463 actions, hash
`afd3c6454756c2cf3cef040dc66d46b54ad9c814362ec644371abf9e5f8a1972`.
Mixed: H5/H7/H8 fail; H1–H4, H6, H9, H10 pass (7/10 gates); no retuning.

## Results — 0236 moving-formation actuation-delay sweep

RFC 0053 deterministic FIFO applied-action queue across delays
`{0,1,2,3,5,8,10,12,15,20,25,30}` on fresh seeds 590150–590169 (20 seeds × 12
delays). Clean 17-feature local BC/DAgger trained at delay 0 (20 teacher + 2 ×
20 DAgger episodes, rows 30,000 → 176,500); shared 64×64 MLP max_iter 300,
sensor range 60. Training/eval 692.8 s.

| Delay | Teacher | Local BC | Local DAgger | DAgger world | DAgger coll | DAgger viol | DAgger min sep | DAgger peak rad |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.00 | 0.05 | 0.95 | 0.95 | 0.05 | 0.00 | 0.96 | 10.75 |
| 1 | 1.00 | 0.00 | 0.95 | 0.95 | 0.05 | 0.00 | 0.96 | 10.76 |
| 2 | 1.00 | 0.00 | 0.95 | 0.95 | 0.05 | 0.00 | 0.96 | 10.78 |
| 3 | 1.00 | 0.00 | 0.95 | 0.95 | 0.05 | 0.00 | 0.96 | 10.79 |
| 5 | 1.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 9.57 | 10.82 |
| 8 | 1.00 | 0.00 | 0.95 | 0.95 | 0.05 | 0.00 | 0.97 | 10.88 |
| 10 | 1.00 | 0.00 | 0.95 | 0.95 | 0.05 | 0.00 | 0.97 | 10.91 |
| 12 | 1.00 | 0.00 | 0.85 | 0.85 | 0.15 | 0.00 | 0.97 | 10.95 |
| 15 | 1.00 | 0.00 | **0.75** | 0.80 | 0.20 | 0.05 | 0.98 | 11.00 |
| 20 | 1.00 | 0.00 | **0.65** | 0.95 | 0.05 | 0.30 | 0.93 | 11.69 |
| 25 | 0.95 | 0.00 | 0.00 | 0.20 | 0.80 | 0.80 | 0.95 | 13.35 |
| 30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.85 | 1.00 | 0.87 | 15.30 |

Teacher 1.00 / 0 collisions / 0 violations through delay 20; delay 25 0.95
task / 1.00 world / 0.05 formation violations; delay 30 0.00 / collisions 0.05
/ violations 0.90. Local BC 0.05 at delay 0 and 0.00 otherwise (collisions
0.40–0.85, violations 0.95–1.00); independent 0.00 / collisions 1.00 all
delays; hover/random 0.00 all (random collisions 0.25, violations 1.00).
Replay exact: local DAgger delay 20 seed 590150, 381 actions, hash
`daf5e5aa53d456730dea02f216cea87fb463c4e6d33af0ae2abaf99cc51a1d5c`.
Mixed: H6 fails; H1–H5 and H7–H9 pass (8/9 gates); no retuning.

## Results — 0237 delay-augmented DAgger

Control: clean delay-0 local BC/DAgger 20 teacher + 2 × 20 DAgger episodes
(rows 30,000 → 176,500). Delay-augmented: 50 teacher + 2 × 50 DAgger episodes
cycling training delays `{0,2,8,12,20}` (10/delay/round; rows 74,580 →
368,672). Both 17-feature local view, sensor range 60, 64×64 MLP max_iter 300.
Evaluated on fresh seeds 610150–610169 across 12 delays (20 seeds; training/eval
751.3 s):

| Delay | Teacher | Control | Delayed BC | Delayed DAgger | Coll | Viol | Min sep | Peak rad | Steps | Score |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.00 | 0.95 | 0.80 | **1.00** | 0.00 | 0.00 | 9.62 | 9.97 | 380.2 | 10.2622 |
| 1 | 1.00 | 0.95 | 0.85 | **1.00** | 0.00 | 0.00 | 9.66 | 9.99 | 379.6 | 10.2622 |
| 2 | 1.00 | 0.95 | 0.80 | **1.00** | 0.00 | 0.00 | 9.70 | 10.01 | 378.9 | 10.2622 |
| 3 | 1.00 | 0.95 | 0.80 | **1.00** | 0.00 | 0.00 | 9.73 | 10.03 | 378.3 | 10.2622 |
| 5 | 1.00 | 0.95 | 0.55 | **1.00** | 0.00 | 0.00 | 9.79 | 10.07 | 377.0 | 10.2623 |
| 8 | 1.00 | 0.90 | 0.45 | **1.00** | 0.00 | 0.00 | 9.86 | 10.11 | 375.1 | 10.2624 |
| 10 | 1.00 | 0.90 | 0.20 | **1.00** | 0.00 | 0.00 | 9.91 | 10.13 | 373.8 | 10.2625 |
| 12 | 1.00 | 0.90 | 0.10 | **1.00** | 0.00 | 0.00 | 9.95 | 10.15 | 372.6 | 10.2627 |
| 15 | 1.00 | 0.80 | 0.05 | **1.00** | 0.00 | 0.00 | 10.00 | 10.19 | 370.5 | 10.2629 |
| 20 | 1.00 | 0.80 | 0.00 | **1.00** | 0.00 | 0.00 | 9.95 | 10.39 | 365.6 | 10.2632 |
| 25 | 1.00 | 0.00 | 0.00 | 0.05 | 0.45 | 0.70 | 0.86 | 17.39 | 1410.9 | 0.7489 |
| 30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.90 | 1.00 | 0.56 | 20.76 | 1471.2 | 0.2235 |

Held-out interpolation delays `{1,3,5,10,15}` are excluded from training and
all reach 1.00 / 0 collisions / 0 violations. Control robust mean (≤20) 0.9050
vs delayed 1.0000 vs delayed BC 0.4600; high-delay mean (15,20) 1.0000 vs
control 0.8000; delayed all-delay mean 0.8375 vs delayed BC 0.3833. Teacher
1.00/0/0 through delay 25, breaks at 30; independent 0.00/collisions 1.00 all.
Replay exact: delayed DAgger delay 20 seed 610150, 367 actions, hash
`27bd3daebdbd39f2a10e592f594555e7fba0bd5d66a780211b7b1f10d1b80526`.
All 12 gates pass; positive; no retuning.

## Results — 0238 wind robustness and wind-augmented DAgger

Wind uses canonical `DroneConfig.wind`. Control: clean default wind 0, 20
teacher + 2 × 20 DAgger episodes (rows 30,000 → 176,500). Wind-augmented: 50
teacher + 2 × 50 DAgger episodes cycling five x-axis training winds
`{(0,0),(±0.2,0),(±0.4,0)}` (10 per wind/round; rows 107,576 → 515,296); both
17-feature local view, sensor range 60, 64×64 MLP max_iter 300. Evaluated on
fresh seeds 630150–630169 across 9 variants (training/eval 757.6 s):

| Variant | Wind | Split | Teacher | Control | Wind BC | Wind DAgger | Coll | Viol | Min sep | Peak rad | Steps | Score |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0,0) | train | 1.00 | 0.90 | 0.00 | **1.00** | 0.00 | 0.00 | 9.56 | 10.04 | 377.8 | 10.2623 |
| x_pos_low | (0.2,0) | train | 1.00 | 0.95 | 0.05 | **1.00** | 0.00 | 0.00 | 9.50 | 10.00 | 410.2 | 10.2618 |
| x_neg_low | (-0.2,0) | train | 1.00 | 0.95 | 0.00 | **1.00** | 0.00 | 0.00 | 9.60 | 10.06 | 381.4 | 10.2627 |
| x_pos_high | (0.4,0) | train | 1.00 | 1.00 | 0.15 | **1.00** | 0.00 | 0.00 | 9.36 | 9.93 | 960.5 | 10.2622 |
| x_neg_high | (-0.4,0) | train | 1.00 | 0.90 | 0.00 | **1.00** | 0.00 | 0.00 | 9.62 | 10.14 | 388.3 | 10.2630 |
| y_pos | (0,0.2) | heldout | 1.00 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.21 | 10.54 | 488.6 | 10.2617 |
| y_neg | (0,-0.2) | heldout | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 8.68 | 9.82 | 485.5 | 10.2623 |
| diag_pos | (0.2,0.2) | heldout | 1.00 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 8.78 | 10.47 | 537.0 | 10.2615 |
| diag_neg | (-0.2,-0.2) | heldout | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 8.53 | 9.80 | 461.6 | 10.2629 |

Teacher 1.00 / 0 collisions / 0 violations / min sep 9.91 all; independent PD
0.00 / collisions 1.00 all. Control nonzero mean 0.7250, all mean 0.7444; wind
DAgger all and nonzero mean 1.0000; wind BC mean 0.0222. Replay exact: wind
DAgger default seed 630150, 376 actions, hash
`546a97116ae91f37c5c38438128d8b4fb2fc2bdfb6a67037657cc04b7235d1d5`.
Mixed: H3 default control (0.90/0.10 collisions) and H9 nonzero improvement
(+0.275 < +0.30) fail; other 10 gates pass; no retuning.

## Results — 0239 velocity-aware observation extrapolation

Both conditions train on the 11 0233 variants with 66 teacher + 2 × 66 DAgger
episodes (6/variant/round; rows local 98,844 → 442,260; velocity 98,844 →
575,168), shared 64×64 MLP, sensor range 60. Local view is 17 features;
velocity-aware view appends normalized mean target vx/vy (19 features).
Extrapolation variants are teacher-solvable (teacher 1.00/0/0 all five).
Evaluated on fresh seeds 650150–650169 (20 seeds × 5 variants; training/eval
732.8 s):

| Variant | Velocity | Teacher | Local DAgger | Velocity DAgger | Coll | Viol | Min sep | Peak rad | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | 1.00 | **1.00** | **1.00** | 0.00 | 0.00 | 9.88 | 10.12 | 438.1 | 10.2616 |
| heldout_very_slow | (0.15,0) | 1.00 | **1.00** | **1.00** | 0.00 | 0.00 | 9.83 | 10.38 | 477.6 | 10.2618 |
| heldout_fast | (1.5,0) | 1.00 | 0.35 | 0.60 | 0.40 | 0.35 | 0.88 | 32.13 | 803.7 | 6.1693 |
| heldout_vertical_high | (0,0.4) | 1.00 | 1.00 | 0.85 | 0.00 | 0.15 | 8.72 | 15.56 | 624.5 | 8.7569 |
| heldout_reverse_fast | (-1.2,0) | 1.00 | 0.10 | 0.00 | 1.00 | 0.65 | 0.94 | 21.59 | 1362.3 | 0.1864 |

Local BC and velocity BC 0.00 all variants; independent PD 0.00 / collisions
1.00 all. Extrapolation mean 0.6125 for both views (H8 requires +0.20); H7
velocity extrapolation fails (fast/vertical/reverse). Replay exact: velocity
DAgger default seed 650150, 372 actions, hash
`417903b4494970ef6c5631d57be3bc681fc4267827bf34a82b4b7f5e998ad017`.
Negative feature-gain: H7/H8 fail; H1–H6, H9, H10 pass (8/10 gates); no
retuning.

## Results — 0240 extrapolation-velocity coverage DAgger

Control trains on the 11 0233 variants with 66 teacher + 2 × 66 DAgger episodes
(6/variant/round; rows 98,844 → 442,260); coverage adds the four 0239
extrapolation velocities `(0.15,0)`, `(1.5,0)`, `(0,0.4)`, `(-1.2,0)` and
trains 75 teacher + 2 × 75 DAgger episodes (15 variants, 5/variant/round; rows
112,264 → 481,328); shared 17-feature local view, 64×64 MLP, sensor range 60.
Fresh seeds 670150–670169 (20 seeds × 9 variants; training/eval 649.4 s):

| Variant | Velocity | Split | Teacher | Control | Coverage BC | Coverage DAgger | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | base | 1.00 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.94 | 10.16 |
| extrap_very_slow | (0.15,0) | extrap_train | 1.00 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.92 | 10.08 |
| extrap_fast | (1.5,0) | extrap_train | 1.00 | 0.65 | 0.00 | **1.00** | 0.00 | 0.00 | 9.93 | 10.01 |
| extrap_vertical_high | (0,0.4) | extrap_train | 1.00 | 1.00 | 0.05 | **1.00** | 0.00 | 0.00 | 7.69 | 10.52 |
| extrap_reverse_fast | (-1.2,0) | extrap_train | 1.00 | 0.00 | 0.10 | **1.00** | 0.00 | 0.00 | 9.85 | 10.28 |
| heldout_slow_mid | (0.2,0) | heldout | 1.00 | 0.95 | 0.00 | **1.00** | 0.00 | 0.00 | 9.92 | 10.10 |
| heldout_fast_extrap | (1.6,0) | heldout | 1.00 | 0.55 | 0.00 | **1.00** | 0.00 | 0.00 | 9.93 | 9.98 |
| heldout_vertical_extrap | (0,0.45) | heldout | 1.00 | 0.85 | 0.00 | **1.00** | 0.00 | 0.00 | 6.94 | 10.57 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 1.00 | 0.00 | 0.15 | **1.00** | 0.00 | 0.00 | 9.81 | 10.31 |

Teacher 1.00 / 0 collisions / 0 violations / min sep 10.04 all; independent PD
0.00 / collisions 1.00 all. Control extrapolation mean 0.6625 vs coverage
1.0000; coverage all mean 1.0000 vs coverage BC 0.0333. Control failures:
fast 0.65 (0.25 formation violations, peak 13.05), reverse 0.00 (1.00
collisions, 0.45 formation violations, peak 15.27); held-out fast 0.55 (0.30
collisions, 0.45 formation/0.30 corridor violations, peak 36.99), reverse 0.00
(1.00 collisions, 0.45 formation violations, peak 23.52). Replay exact:
coverage DAgger default seed 670150, 379 actions, hash
`197b638aca15d04b55e2753d3cca076cf9b7324c0827dfbdd7f70f1435460ff8`.
All 12 gates pass; no retuning.

## Results — 0241 noise-augmented extrapolation-velocity coverage DAgger

Control trains on the 15 0240 variants at noise 0 with 60 teacher + 2 × 60
DAgger episodes (4/variant/round; rows 89,816 → 424,412); noisy coverage uses
the same 15 variants/budget cycling training noise `{0,0.05,0.1,0.2}` (paired
deterministic schedule, one episode per variant×level/round; rows 89,816 →
551,144). Fresh seeds 690150–690169 (20 seeds × 5 eval variants × 4 noise
levels; training/eval 942.4 s):

| Variant | Velocity | Noise | Clean DAgger | Noisy DAgger | Noisy coll | Noisy viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | 0.00 | 1.00 | **1.00** | 0.00 | 0.00 | 9.35 | 10.83 |
| default | (0.6,0) | 0.05 | 1.00 | **1.00** | 0.00 | 0.00 | 9.34 | 10.89 |
| default | (0.6,0) | 0.10 | 0.35 | **1.00** | 0.00 | 0.00 | 9.37 | 10.85 |
| default | (0.6,0) | 0.20 | 0.00 | **1.00** | 0.00 | 0.00 | 9.43 | 10.63 |
| heldout_slow_mid | (0.2,0) | 0.00 | 1.00 | 0.85 | 0.00 | 0.15 | 9.37 | 11.29 |
| heldout_slow_mid | (0.2,0) | 0.05 | 1.00 | 0.90 | 0.00 | 0.10 | 9.36 | 11.34 |
| heldout_slow_mid | (0.2,0) | 0.10 | 0.30 | 0.95 | 0.00 | 0.05 | 9.39 | 11.30 |
| heldout_slow_mid | (0.2,0) | 0.20 | 0.00 | 0.95 | 0.00 | 0.05 | 9.45 | 11.08 |
| heldout_fast_extrap | (1.6,0) | 0.00 | 1.00 | **1.00** | 0.00 | 0.00 | 7.00 | 10.15 |
| heldout_fast_extrap | (1.6,0) | 0.05 | 0.60 | **1.00** | 0.00 | 0.00 | 7.25 | 10.16 |
| heldout_fast_extrap | (1.6,0) | 0.10 | 0.20 | **1.00** | 0.00 | 0.00 | 7.47 | 10.16 |
| heldout_fast_extrap | (1.6,0) | 0.20 | 0.00 | **1.00** | 0.00 | 0.00 | 7.78 | 10.18 |
| heldout_vertical_extrap | (0,0.45) | 0.00 | 0.95 | 0.55 | 0.00 | 0.45 | 9.35 | 12.70 |
| heldout_vertical_extrap | (0,0.45) | 0.05 | 1.00 | 0.55 | 0.00 | 0.45 | 9.34 | 12.59 |
| heldout_vertical_extrap | (0,0.45) | 0.10 | 0.45 | 0.55 | 0.00 | 0.45 | 9.37 | 12.44 |
| heldout_vertical_extrap | (0,0.45) | 0.20 | 0.00 | 0.70 | 0.00 | 0.30 | 9.44 | 12.25 |
| heldout_reverse_extrap | (-1.4,0) | 0.00 | 1.00 | 0.80 | 0.00 | 0.20 | 6.04 | 12.74 |
| heldout_reverse_extrap | (-1.4,0) | 0.05 | 0.85 | 0.85 | 0.00 | 0.15 | 5.95 | 12.78 |
| heldout_reverse_extrap | (-1.4,0) | 0.10 | 0.25 | 0.85 | 0.00 | 0.15 | 6.00 | 12.94 |
| heldout_reverse_extrap | (-1.4,0) | 0.20 | 0.00 | 0.75 | 0.10 | 0.15 | 0.85 | 13.02 |

Teacher 1.00 / 0 collisions / 0 violations / min sep 10.07 all five;
independent PD 0.00 / collisions 1.00 all. Clean control zero-noise mean 0.99
vs noisy 0.84; high-noise mean 0.00 vs noisy 0.88 (+0.88); noisy BC high-noise
mean 0.12 (0.00–0.20; collisions 0.65–1.00, violations 0.75–1.00). Default and
heldout_fast are 1.00 / 0 / 0 all levels for noisy coverage; vertical world
success is 1.00 all levels but formation violations 0.45/0.45/0.45/0.30; reverse
world 1.00/1.00/1.00/0.90 with formation violations 0.20/0.15/0.15/0.15 and
noise-0.2 collision 0.10 / min sep 0.85; slow_mid world 1.00 all with formation
violations 0.15/0.10/0.05/0.05. Replay exact: noisy coverage DAgger noise 0.20
default seed 690150, 388 actions, hash
`14b4ef1c212340a2d5fdb3f6b03345435bebab1d8e4c88d051a47cae3b7d56ed`.
Mixed: H5 clean transfer, H7 all-level success, H8 all-level safety fail; other
8 gates pass; no retuning.

## Results — 0243 offline recovery-flight-log control

Offline log collection records clean teacher labels on states reached by
executing teacher action plus seeded Gaussian action noise `N(0, level)` at
cycling levels `{0,0.5,1.0,1.5}` (clipped to `[-1,1]`), with zero online
student queries. Conditions: clean 30-episode log BC (44,984 rows);
row-matched clean 43-episode BC (64,472 rows); recovery 30-episode log BC
(63,736 rows). Shared 17-feature local view, 64×64 MLP, sensor range 60.
Fresh seeds 730150–730169 (20 seeds; 84.3 s):

| Policy | Task succ | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak rad | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.00 | 0.00 | 1.00 | 0.35 | 0.35 | 0.00 | 0.33 | 11.36 | 97.0 | 0.0800 |
| teacher | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.09 | 9.82 | 375.0 | 10.2618 |
| clean_log_bc | 0.00 | 0.00 | 0.85 | 1.00 | 1.00 | 1.00 | 0.03 | 74.78 | 1488.3 | 0.0421 |
| clean_matched_bc | 0.35 | 0.35 | 0.65 | 0.65 | 0.65 | 0.65 | 0.01 | 69.25 | 1075.5 | 3.6389 |
| recovery_log_bc | **1.00** | **1.00** | **0.00** | **0.00** | **0.00** | **0.00** | 9.45 | 10.52 | 406.6 | 10.2619 |

Summary: recovery-minus-clean +1.00, recovery-minus-matched +0.65. Replay
exact: recovery BC seed 730150, 381 actions, hash
`81d169bc30d428f8b186b54933f3bbabdc4dbda4df8c3130e473a84870785468`.
All 10 gates pass; no retuning.

## Results — 0244 offline recovery-flight-log velocity coverage

Offline log collection uses the same recovery mechanism with zero online
student queries (`student_queries=0`): clean teacher labels; executed actions
perturbed at cycling levels `{0,0.5,1.0,1.5}`. Conditions: clean 75 episodes
(112,264 rows); row-matched clean 110 episodes (164,656 rows); recovery 75
episodes cycling 15 variants × perturbation levels (167,012 rows). Eval
default + four extrap-train + four heldout velocities; fresh seeds
750150–750169 (20 seeds × 9 variants; 532.3 s):

| Variant | Split | Velocity | Teacher | Clean | Matched | Recovery | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | base | (0.6,0) | 1.00 | 0.20 | 0.00 | 0.95 | 0.05 | 0.00 | 0.96 | 10.70 |
| extrap_very_slow | extrap_train | (0.15,0) | 1.00 | 0.00 | 0.00 | 0.80 | 0.00 | 0.05 | 9.47 | 11.04 |
| extrap_fast | extrap_train | (1.5,0) | 1.00 | 0.00 | 0.00 | 0.25 | 0.75 | 0.75 | 0.87 | 40.72 |
| extrap_vertical_high | extrap_train | (0,0.4) | 1.00 | 0.00 | 0.00 | 0.80 | 0.00 | 0.20 | 9.97 | 11.60 |
| extrap_reverse_fast | extrap_train | (-1.2,0) | 1.00 | 0.00 | 0.00 | 0.55 | 0.10 | 0.30 | 0.97 | 11.94 |
| heldout_slow_mid | heldout | (0.2,0) | 1.00 | 0.00 | 0.00 | 0.80 | 0.00 | 0.05 | 9.50 | 11.02 |
| heldout_fast_extrap | heldout | (1.6,0) | 1.00 | 0.00 | 0.00 | 0.15 | 0.85 | 0.85 | 0.88 | 57.87 |
| heldout_vertical_extrap | heldout | (0,0.45) | 1.00 | 0.00 | 0.00 | 0.45 | 0.00 | 0.55 | 9.91 | 11.64 |
| heldout_reverse_extrap | heldout | (-1.4,0) | 1.00 | 0.00 | 0.00 | 0.05 | 0.20 | 0.50 | 0.94 | 13.81 |

Teacher 1.00 / 0 / 0 all nine (min sep 10.05, peak 9.66); independent PD 0.00
/ collisions 1.00 all. Clean mean 0.0222 vs matched 0.0000 vs recovery 0.5333
(extrap 0.6000, heldout 0.3625); recovery-minus-clean +0.5111,
recovery-minus-matched +0.5333. Replay exact: recovery BC default seed 750150,
759 actions, hash
`8c513ddb567361fdc2892f0c38d665c91f054f07377f5aed2fe5e1ab67011308`.
Mixed: H5 all-variant recovery and H6 recovery safety fail; other 8 gates pass;
no retuning.

## Results — 0245 2×-budget offline recovery-flight-log velocity coverage

Same 15 variants, 9 eval variants, perturbation levels `{0,0.5,1.0,1.5}`, and
zero online student queries as 0244, doubled to clean 150 episodes (224,492
rows), row-matched clean 220 episodes (329,264 rows), and recovery 150
episodes (334,704 rows). Fresh seeds 770150–770169 (20 seeds × 9 variants;
492.8 s):

| Variant | Split | Velocity | Teacher | Clean | Matched | Recovery | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | base | (0.6,0) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.99 | 10.22 |
| extrap_very_slow | extrap_train | (0.15,0) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.70 | 10.22 |
| extrap_fast | extrap_train | (1.5,0) | 1.00 | 0.05 | 0.00 | **1.00** | 0.00 | 0.00 | 9.91 | 9.94 |
| extrap_vertical_high | extrap_train | (0,0.4) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 10.04 | 10.43 |
| extrap_reverse_fast | extrap_train | (-1.2,0) | 1.00 | 0.00 | 0.00 | 0.55 | 0.05 | 0.05 | 0.96 | 11.12 |
| heldout_slow_mid | heldout | (0.2,0) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.95 | 10.23 |
| heldout_fast_extrap | heldout | (1.6,0) | 1.00 | 0.05 | 0.00 | **1.00** | 0.00 | 0.00 | 9.89 | 9.95 |
| heldout_vertical_extrap | heldout | (0,0.45) | 1.00 | 0.00 | 0.00 | 0.95 | 0.00 | 0.05 | 10.05 | 10.53 |
| heldout_reverse_extrap | heldout | (-1.4,0) | 1.00 | 0.00 | 0.00 | 0.60 | 0.00 | 0.00 | 1.09 | 10.97 |

Teacher 1.00 / 0 / 0 all (min sep 10.26, peak 10.01); independent 0.00 /
collisions 1.00 all. Clean mean 0.0111 vs matched 0.0000 vs recovery 0.9000
(extrap 0.8875, heldout 0.8875); recovery-minus-clean +0.8889,
recovery-minus-matched +0.9000. Reverse variants are timeouts/close flybys
(0.55 with 0.05 collisions/0.05 formation, min sep 0.96; 0.60 with 0/0
violations but min sep 1.09); heldout_vertical has 0.05 corridor violation.
Replay exact: recovery BC default seed 770150, 391 actions, hash
`336bfbc79c41f4f034f982bf867386dcf2fc76235e4234b8e2a64f7fb6fa2ca0`.
Mixed: H5/H6 fail; other 8 gates pass; no retuning.

## Results — 0246 reverse-weighted offline recovery-flight-log coverage

Same 2× budget and conditions as 0245, but the recovery log uses a 19-entry
schedule weighting `reverse_target` and `extrap_reverse_fast` 3× each (clean
and row-matched clean remain uniform 15-variant schedules). Fresh seeds
790150–790169 (20 seeds × 9 variants; 626.5 s):

| Variant | Split | Velocity | Teacher | Clean | Matched | Recovery | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | base | (0.6,0) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.67 | 10.38 |
| extrap_very_slow | extrap_train | (0.15,0) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.29 | 10.63 |
| extrap_fast | extrap_train | (1.5,0) | 1.00 | 0.00 | 0.00 | 0.60 | 0.40 | 0.40 | 0.86 | 37.76 |
| extrap_vertical_high | extrap_train | (0,0.4) | 1.00 | 0.00 | 0.00 | 0.60 | 0.00 | 0.40 | 9.42 | 10.12 |
| extrap_reverse_fast | extrap_train | (-1.2,0) | 1.00 | 0.00 | 0.00 | 0.10 | 0.90 | 0.30 | 0.92 | 15.33 |
| heldout_slow_mid | heldout | (0.2,0) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.44 | 10.59 |
| heldout_fast_extrap | heldout | (1.6,0) | 1.00 | 0.00 | 0.00 | 0.60 | 0.40 | 0.40 | 0.88 | 49.89 |
| heldout_vertical_extrap | heldout | (0,0.45) | 1.00 | 0.00 | 0.00 | 0.60 | 0.00 | 0.40 | 9.34 | 10.14 |
| heldout_reverse_extrap | heldout | (-1.4,0) | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.40 | 0.92 | 22.94 |

Teacher 1.00 / 0 / 0 all (min sep 9.98, peak 10.01); independent 0.00 /
collisions 1.00 all. Clean/matched all 0.0000. Recovery mean 0.6111 (extrap
0.5750, heldout 0.5500), below 0245 uniform 0.9000; fast 0.60/0.40
collisions/0.40 formation, vertical 0.60 task/1.00 world with 0.40 corridor,
extrap_reverse_fast 0.10/0.90 collisions/0.30 formation, heldout_reverse 0.00
/1.00 collisions/0.40 formation. Replay exact: default seed 790150, 382
actions, hash
`0e496f9220452ef1fdbeaa1bc0e10c0ad0e9d2b6e91ade42bff4f8d90193d09d`.
Negative/mixed: H5/H6 fail; other 8 gates pass; no retuning.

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

### 0233 robustness gates

| Gate | Threshold | 0233 |
|---|---|---|
| H1 teacher robust | every variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 0 / 0 / 0 / ≥6.43 |
| H2 independent fails all | every variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 local BC weak | mean local BC success ≤0.20 | pass, 0.0000 |
| H4 default preserved | default DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 |
| H5 collision safety preserved | every variant DAgger collisions ≤0.05, min sep ≥4 | fail: low_lane 0.85, high_lane 0.30, wide_travel 0.85, far_travel 1.00, large_formation 0.35, fast_target 1.00 |
| H6 constraints preserved | every variant DAgger formation/corridor violations ≤0.05 | fail: wide/far formation 1.00, large 0.15, fast 0.40, vertical corridor 1.00 |
| H7 non-travel geometry generalizes | low/high lane, small/large formation success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | fail: low_lane 0.15, high_lane 0.70, large_formation 0.65; only small_formation 1.00 |
| H8 target velocity generalizes | slow/fast/reverse/vertical success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | fail: only slow_target 1.00; fast/reverse/vertical 0.00 |
| H9 DAgger over BC | mean DAgger ≥ mean BC +0.40 | pass, 0.4091 vs 0.0000 |
| H10 replay/hash | exact | pass |
| H11 cost | rows/episodes/variants/seconds reported | pass |

### 0234 coverage DAgger gates

| Gate | Threshold | 0234 |
|---|---|---|
| H1 teacher robust | every training+heldout variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 0 / 0 / 0 / ≥6.44 |
| H2 independent fails all | every variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 default preserved | default coverage task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 |
| H4 seen travel recovered | wide/far travel coverage task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 |
| H5 seen lane/formation recovered | low/high lane, small/large formation coverage task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | pass, 0.95–1.00 / 0.00 / 0.00–0.05 |
| H6 seen velocity recovered | slow/fast/reverse/vertical target coverage task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | pass, all 1.00 / 0.00 / 0.00 / 0.00 |
| H7 held-out transfer | every held-out variant coverage task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | pass, all 1.00 / 0.00 / 0.00 / 0.00 |
| H8 collision safety | every variant coverage collisions ≤0.05, min sep ≥4 | pass, 0.00 / ≥5.80 |
| H9 constraints preserved | every variant coverage formation/corridor violations ≤0.05 | pass, ≤0.05 / 0.00 |
| H10 coverage improves failures | mean coverage on 8 failing variants ≥ control +0.30 | pass, 0.99375 vs 0.21875 (+0.775) |
| H11 coverage over BC | mean coverage ≥ mean coverage BC +0.40 | pass, 0.9967 vs 0.0233 (+0.973) |
| H12 replay/hash | exact | pass |
| H13 cost | rows/episodes/variants/seconds reported | pass |

### 0235 observation-noise gates

| Gate | Threshold | 0235 |
|---|---|---|
| H1 teacher robust | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 / 9.94 |
| H2 independent fails | task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 clean zero-noise works | clean DAgger noise 0 task ≥0.80 | pass, 1.00 |
| H4 clean degrades | clean DAgger 0 minus max-noise success ≥0.30 | pass, 1.00 vs 0.50 (+0.50) |
| H5 noisy BC improves high noise | noisy BC max-noise success ≥ clean max +0.30 | fail, 0.40 vs 0.50 + 0.30 |
| H6 noisy DAgger improves high noise | noisy DAgger max-noise success ≥ clean max +0.30 | pass, 0.80 vs 0.50 + 0.30 |
| H7 noisy BC robust | every level success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | fail, success 0.40–0.70, collisions up to 0.30, violations up to 0.60 |
| H8 noisy DAgger robust | every level success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | fail, success 0.75–0.80, collisions 0.15, violations 0.10 |
| H9 replay/hash | exact | pass |
| H10 cost | rows/episodes/levels/seconds reported | pass |

### 0236 actuation-delay gates

| Gate | Threshold | 0236 |
|---|---|---|
| H1 teacher zero delay | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 / 9.93 |
| H2 independent zero delay fails | task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 local DAgger zero delay | task ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 0.95 / 0.05 / 0.00 |
| H4 local BC zero delay fails | task ≤0.20 | pass, 0.05 |
| H5 teacher robust through delay 20 | every delay ≤20 task ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, teacher 1.00 / 0 / 0 through delay 20 |
| H6 local DAgger robust through delay 20 | every delay ≤20 task ≥0.80, collisions ≤0.05, violations ≤0.05 | fail, delay 15 task 0.75 / collisions 0.20 / violations 0.05; delay 20 task 0.65 / violations 0.30 |
| H7 teacher max-delay breaks | delay 30 teacher task ≤0.20 | pass, 0.00 |
| H8 replay/hash | exact | pass |
| H9 cost | rows/seeds/delays/seconds reported | pass |

### 0237 delay-augmented DAgger gates

| Gate | Threshold | 0237 |
|---|---|---|
| H1 teacher zero delay | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 / 10.09 |
| H2 independent zero delay fails | task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 control zero delay works | task ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 0.95 / 0.05 / 0.00 |
| H4 delayed BC max robust delay fails | delayed BC task at delay 20 ≤0.20 | pass, 0.00 |
| H5 teacher robust through delay 20 | every delay ≤20 teacher task ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 1.00 / 0 / 0 through delay 20 |
| H6 teacher max-delay breaks | delay 30 teacher task ≤0.20 | pass, 0.00 |
| H7 delayed DAgger robust through delay 20 | every delay ≤20 delayed DAgger task ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, all 1.00 / 0 / 0 |
| H8 held-out delay transfer | every held-out delay {1,3,5,10,15} delayed DAgger task ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, all 1.00 / 0 / 0 |
| H9 delayed DAgger high-delay floor | mean delayed DAgger success at {15,20} ≥0.90 | pass, 1.00 |
| H10 delayed DAgger over BC | mean delayed DAgger over delays ≤20 ≥ mean delayed BC +0.40 | pass, 1.0000 vs 0.4600 (+0.540) |
| H11 replay/hash | exact | pass |
| H12 cost | rows/seeds/delays/seconds reported | pass |

### 0238 wind robustness gates

| Gate | Threshold | 0238 |
|---|---|---|
| H1 teacher robust | every variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 / 9.91 |
| H2 independent fails all | every variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 default control works | default control task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | fail, 0.90 / 0.90 / 0.10 collisions / 0.00 violations |
| H4 default wind works | default wind DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 |
| H5 trained winds recovered | all five training variants wind DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, all 1.00 / 0.00 / 0.00 |
| H6 held-out winds transfer | all four held-out variants wind DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, all 1.00 / 0.00 / 0.00 |
| H7 collision safety | every variant wind DAgger collisions ≤0.05, min sep ≥4 | pass, 0.00 / ≥8.53 |
| H8 constraints preserved | every variant wind DAgger formation/corridor violations ≤0.05 | pass, 0.00 / 0.00 |
| H9 wind improves nonzero | mean wind over 8 nonzero variants ≥ mean control +0.30 | fail, 1.0000 vs 0.7250 (+0.275 < 0.30) |
| H10 wind over BC | mean wind over all 9 variants ≥ mean wind BC +0.40 | pass, 1.0000 vs 0.0222 (+0.978) |
| H11 replay/hash | exact | pass |
| H12 cost | rows/seeds/variants/seconds reported | pass |

### 0239 velocity-aware observation gates

| Gate | Threshold | 0239 |
|---|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 0 / 0 / 0 / 9.97 |
| H2 independent fails all | every variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 local default works | default local DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 |
| H4 velocity default works | default velocity DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 |
| H5 local BC weak | mean local BC success ≤0.20 | pass, 0.00 |
| H6 velocity BC weak | mean velocity BC success ≤0.20 | pass, 0.00 |
| H7 velocity extrapolation | every extrap variant velocity DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | fail, fast 0.60/0.40 collisions, vertical 0.85/0.15 violations, reverse 0.00/1.00 collisions |
| H8 velocity over local extrap | mean velocity DAgger extrap ≥ mean local +0.20 | fail, 0.6125 vs 0.6125 |
| H9 replay/hash | exact | pass |
| H10 cost | rows/seeds/variants/seconds reported | pass |

### 0240 extrapolation-velocity coverage gates

| Gate | Threshold | 0240 |
|---|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 0 / 0 / 0 / 10.04 |
| H2 independent fails all | every variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 control default works | default control DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 |
| H4 coverage default works | default coverage DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 |
| H5 extrapolation recovered | every extrap_train variant coverage DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, all four 1.00 / 0.00 / 0.00 |
| H6 held-out velocity transfer | every heldout variant coverage DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, all four 1.00 / 0.00 / 0.00 |
| H7 collision safety | every variant coverage DAgger collisions ≤0.05, min sep ≥4 | pass, 0.00 / min 6.94 |
| H8 constraints preserved | every variant coverage DAgger formation/corridor violations ≤0.05 | pass, 0.00 / 0.00 |
| H9 coverage improves extrap | mean coverage DAgger extrap ≥ mean control +0.30 | pass, 1.0000 vs 0.6625 (+0.3375) |
| H10 coverage over BC | mean coverage DAgger over nine eval variants ≥ mean coverage BC +0.40 | pass, 1.0000 vs 0.0333 |
| H11 replay/hash | exact (coverage DAgger default seed 670150) | pass |
| H12 cost | rows/seeds/variants/seconds reported | pass |

### 0241 noise-augmented coverage gates

| Gate | Threshold | 0241 |
|---|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 1.00 / 0 / 0 / 0 / 10.07 |
| H2 independent fails all | every eval variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 control default works | default control DAgger noise 0 task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 |
| H4 control held-out clean | every heldout variant control DAgger noise 0 task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, all four 1.00 |
| H5 noisy clean transfer | every eval variant noisy coverage DAgger noise 0 task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | fail, slow 0.85/0.15 form viol, vertical 0.55/0.45 form viol, reverse 0.80/0.20 form viol |
| H6 noisy improves high noise | mean noisy max-noise success ≥ mean control +0.30 | pass, 0.8800 vs 0.0000 (+0.8800) |
| H7 noisy all-level success | every variant × noise noisy task/world ≥0.80 | fail, vertical 0.55–0.70, reverse 0.80/0.85/0.85/0.75, slow 0.85/0.90 |
| H8 noisy all-level safety | every variant × noise collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | fail, vertical formation 0.30–0.45, reverse 0.15–0.20 + noise-0.2 collision 0.10/min sep 0.85, slow 0.05–0.15 |
| H9 noisy BC weak at high noise | mean noisy BC max-noise success ≤0.20 | pass, 0.1200 |
| H10 replay/hash | exact (noisy coverage DAgger noise 0.20 default seed 690150) | pass |
| H11 cost | rows/seeds/variants/levels/seconds reported | pass |

### 0243 offline recovery-flight-log gates

| Gate | Threshold | 0243 |
|---|---|---|
| H1 teacher robust | teacher task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 10.09 |
| H2 independent fails | independent task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 clean log BC weak | clean 30-episode BC task success ≤0.20 | pass, 0.00 |
| H4 recovery over row-matched clean | recovery ≥ row-matched clean +0.40 | pass, 1.00 vs 0.35 (+0.65) |
| H5 recovery success and constraints | recovery task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 |
| H6 recovery separation margin | recovery min sep ≥4 | pass, 9.45 |
| H7 recovery over clean | recovery ≥ clean +0.40 | pass, 1.00 vs 0.00 (+1.00) |
| H8 recovery near teacher score | recovery score ≥0.85 × teacher | pass, 10.2619 vs 10.2618 |
| H9 replay/hash | exact (recovery BC seed 730150) | pass |
| H10 cost | rows/episodes/perturbation levels/seconds reported | pass |

### 0244 offline recovery-flight-log coverage gates

| Gate | Threshold | 0244 |
|---|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 0 / 0 / 0 / 10.05 |
| H2 independent fails all | every eval variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 clean log BC weak | clean mean success ≤0.20 | pass, 0.0222 |
| H4 matched clean BC weak | matched clean mean success ≤0.20 | pass, 0.0000 |
| H5 recovery all variants clean | every eval variant recovery task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | fail, extrap_fast 0.25/0.75 collisions, heldout_fast 0.15/0.85 collisions, heldout_vertical 0.45/0.25 formation+0.50 corridor, heldout_reverse 0.05/0.20 collisions+0.50 formation, reverse 0.55, vertical 0.80/0.20 formation, slow 0.80/0.05, default 0.05 collisions |
| H6 recovery safety and constraints | every eval variant collisions ≤0.05, min sep ≥4, formation/corridor violations ≤0.05 | fail, collisions up to 0.85, min sep 0.87, formation up to 0.85, corridor up to 0.50 |
| H7 recovery over clean | mean recovery ≥ mean clean +0.40 | pass, 0.5333 vs 0.0222 (+0.5111) |
| H8 recovery over matched clean | mean recovery ≥ mean matched +0.40 | pass, 0.5333 vs 0.0000 (+0.5333) |
| H9 replay/hash | exact (recovery BC default seed 750150) | pass |
| H10 cost | rows/episodes/variants/perturbation levels/seconds reported | pass |

### 0245 2×-budget offline recovery-coverage gates

| Gate | Threshold | 0245 |
|---|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 0 / 0 / 0 / 10.26 |
| H2 independent fails all | every eval variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 clean log BC weak | clean mean success ≤0.20 | pass, 0.0111 |
| H4 matched clean BC weak | row-matched clean mean success ≤0.20 | pass, 0.0000 |
| H5 recovery all variants clean | every eval variant recovery task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | fail, extrap_reverse_fast 0.55 (0.05 collisions/0.05 formation), heldout_reverse 0.60, heldout_vertical 0.95 (0.05 corridor) |
| H6 recovery safety and constraints | every eval variant collisions ≤0.05, min sep ≥4, formation/corridor violations ≤0.05 | fail, reverse min sep 0.96/1.09, reverse collisions/formation 0.05, heldout vertical corridor 0.05 |
| H7 recovery over clean | mean recovery ≥ mean clean +0.40 | pass, 0.9000 vs 0.0111 (+0.8889) |
| H8 recovery over matched clean | mean recovery ≥ mean matched +0.40 | pass, 0.9000 vs 0.0000 (+0.9000) |
| H9 replay/hash | exact (recovery BC default seed 770150) | pass |
| H10 cost | rows/episodes/variants/perturbation levels/seconds reported | pass |

### 0246 reverse-weighted offline recovery-coverage gates

| Gate | Threshold | 0246 |
|---|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 0 / 0 / 0 / 9.98 |
| H2 independent fails all | every eval variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 clean log BC weak | clean mean success ≤0.20 | pass, 0.0000 |
| H4 matched clean BC weak | row-matched clean mean success ≤0.20 | pass, 0.0000 |
| H5 recovery all variants clean | every eval variant recovery task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | fail, fast/heldout fast 0.60 with 0.40 collisions/0.40 formation, vertical 0.60 with 0.40 corridor, extrap_reverse 0.10 with 0.90 collisions/0.30 formation, heldout_reverse 0.00 with 1.00 collisions/0.40 formation |
| H6 recovery safety and constraints | every eval variant collisions ≤0.05, min sep ≥4, formation/corridor violations ≤0.05 | fail, collisions up to 1.00, min sep 0.86, formation up to 0.40, corridor up to 0.40 |
| H7 recovery over clean | mean recovery ≥ mean clean +0.40 | pass, 0.6111 vs 0.0000 (+0.6111) |
| H8 recovery over matched clean | mean recovery ≥ mean matched +0.40 | pass, 0.6111 vs 0.0000 (+0.6111) |
| H9 replay/hash | exact (recovery BC default seed 790150) | pass |
| H10 cost | rows/episodes/variants/perturbation levels/seconds reported | pass |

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
- **Robustness audit is mixed/negative (0233).** The 17-feature local-view
  policy trained only on default geometry/velocity preserves default, small
  formation, and slow target (1.00), but loses lane shifts (collisions
  0.85/0.30), travel shifts (collisions 0.85–1.00, formation violations 1.00,
  peaks 16.28/22.94), large formation (0.65, 0.35 collisions, 0.15 formation
  violations), fast target (0.00, 1.00 collisions, 0.40 formation violations),
  reverse target (0.00 timeout, no collisions/violations), and vertical target
  (0.00, corridor violations 1.00). Teacher succeeds 1.00 on all eleven.
  H5–H8 fail; do not retune on formal seeds; coverage/velocity-aware training
  requires a fresh pre-registration.
- **Coverage DAgger recovers the 0233 failures and transfers (0234).** Across
  all 11 training variants + 4 held-out combinations, coverage DAgger reaches
  1.00 on 14/15 variants and 0.95 on `large_formation` (one seed with 0.05
  formation violation, peak 11.007 vs limit 11.0, zero collisions), mean
  0.9967 vs control 0.4733 and coverage BC 0.0233; all four held-out variants
  1.00 with zero collisions/violations. Do not retune; BC remains insufficient.
- **Local observation-noise robustness is mixed (0235).** Clean DAgger is 1.00
  at noise 0–0.02 and 0.10, 0.95 at 0.05, then 0.50 at 0.20 (0.20 collisions,
  0.45 formation violations, peak 32.30). Noise-augmented DAgger recovers
  max-noise success to 0.80 (H6 passes at exact threshold) but stays 0.75 at
  0–0.10 with 0.15 collisions/0.10 formation violations all levels (H8 fails);
  noisy BC is 0.40–0.70 with violations up to 0.60 (H5/H7 fail). H1–H4, H6,
  H9, H10 pass (7/10 gates); do not retune.
- **Actuation-delay robustness is mixed (0236).** Teacher is 1.00/0/0 through
  delay 20, 0.95 at 25 (0.05 formation violations), breaks at 30; local DAgger
  is 0.95 at delays 0–3 (0.05 collisions), 1.00 at 5, 0.95 at 8–10, 0.85 at
  12, 0.75/0.20 collisions at 15, 0.65/0.30 formation violations at 20 (peak
  11.69), then fails at 25–30. H6 fails; H1–H5 and H7–H9 pass (8/9 gates); do
  not retune.
- **Delay-augmented DAgger recovers robust delay control (0237).** Training
  across delays `{0,2,8,12,20}` yields 1.00 task/world / 0 collisions / 0
  violations at every delay 0–20, including held-out interpolation delays
  `{1,3,5,10,15}`; robust mean 1.00 vs control 0.905 vs delayed BC 0.46;
  high-delay mean 1.00 vs control 0.80. Delayed BC works at low delays
  (0.80–0.85) but falls to 0.00 at delay 20 with 1.00 collisions/violations.
  Fails at delay 25–30 (0.05/0.00 task); do not claim extrapolation beyond 20.
- **Wind-augmented DAgger works across trained and held-out winds, but the
  audit is mixed (0238).** Wind DAgger is 1.00 task/world / 0 collisions / 0
  violations on all nine variants (five x-axis training winds + four held-out
  y/diagonal winds; min sep 8.53–9.62, peak 9.80–10.54), vs control all mean
  0.7444 / nonzero 0.7250 and wind BC 0.0222. However H3 fails (clean default
  control 0.90/0.10 collisions) and H9 misses by 0.025 (1.00 vs 0.725 + 0.30);
  10/12 gates pass; do not retune.
- **Velocity-aware observation is negative for extrapolation (0239).**
  Adding canonical mean target-vx/vy channels (19 features) does not improve
  unseen-velocity extrapolation vs the 17-feature local view (both 0.6125 mean;
  fast 0.60 vs 0.35 but vertical 0.85 vs 1.00 and reverse 0.00 vs 0.10); both
  views fail far extrapolation safety/constraints; H7/H8 fail, 8/10 gates pass.
- **Extrapolation-velocity coverage recovers and transfers (0240).** Adding
  the four 0239 extrapolation velocities to the 11-variant coverage set
  (15 variants, 75 teacher + 2×75 DAgger episodes) yields 1.00 task/world / 0
  collisions / 0 formation+corridor violations on all nine evaluated variants,
  including four fresh held-out velocities (`(0.2,0)`, `(1.6,0)`, `(0,0.45)`,
  `(-1.4,0)`; min sep ≥6.94, peak ≤10.57), vs control extrapolation mean
  0.6625 and coverage BC 0.0333. All 12 gates pass; do not retune; BC remains
  insufficient (collisions/violations 0.85–1.00 where it succeeds).
- **Noise-augmented extrapolation-velocity coverage is mixed (0241).** Noisy
  coverage lifts high-noise mean success from 0.00 control to 0.88 (+0.88) and
  keeps default/fast at 1.00 across noise 0–0.2, but vertical heldout has
  formation violations 0.30–0.45, reverse heldout has formation violations
  0.15–0.20 plus noise-0.2 collision 0.10/min sep 0.85, slow heldout has
  formation violations 0.05–0.15; zero-noise mean drops to 0.84 vs control
  0.99; noisy BC high-noise 0.12. H5/H7/H8 fail (8/11 gates); do not retune.
- **Offline recovery-flight-log control closes the BC gap (0243).** Clean
  teacher labels recorded on trajectories perturbed at levels
  `{0,0.5,1.0,1.5}` (30 episodes, 63,736 rows, zero online student queries)
  reach 1.00 task/world / 0 collisions / 0 violations / min sep 9.45 / score
  10.2619, matching teacher (10.2618), while clean 30-episode BC is 0.00 and
  row-matched 43-episode clean BC is only 0.35. All 10 gates pass; recovery
  coverage, not row count, drives the gain; do not retune.
- **Offline recovery velocity coverage is mixed (0244).** Spreading the same
  recovery mechanism over 15 variants at 75 episodes raises mean success from
  0.0222 clean / 0.0000 matched to 0.5333 and default to 0.95, but hard heldout
  cases fail: `heldout_fast_extrap` 0.15 with 0.85 collisions, vertical
  heldout 0.45 task / 1.00 world with 0.25 formation+0.50 corridor, reverse
  heldout 0.05 with 0.20 collisions+0.50 formation, and default has 0.05
  collisions. H5/H6 fail (8/10 gates); do not retune; a broader offline
  curriculum is a new pre-registration.
- **2×-budget offline recovery coverage is mixed (0245).** Doubling recovery
  budget lifts 9-variant mean success from 0.5333 to 0.9000 (clean 0.0111,
  matched 0.0000); six variants reach 1.00, held-out vertical 0.95 with 0.05
  corridor violation, reverse variants remain 0.55 (0.05 collisions/0.05
  formation, min sep 0.96) and 0.60 (0.00 collisions/violations but min sep
  1.09, timeouts). H5/H6 fail (8/10 gates); do not retune; reverse-focused
  offline curricula or alternative offline algorithms are new
  pre-registrations.
- **Reverse weighting is negative/mixed (0246).** Oversampling the two reverse
  training variants 3× drops mean recovery success to 0.6111 (below 0245
  uniform 0.9000): fast/vertical 0.60, extrap_reverse_fast 0.10 (0.90
  collisions), heldout_reverse 0.00 (1.00 collisions), only default/very-slow/
  slow-mid 1.00; clean/matched 0.0000. H5/H6 fail (8/10 gates); do not tune
  weights further; a different structured offline method is a new
  pre-registration.
- **Remaining axes are open.** Noise-history/recurrent filtering, broader or
  structured offline recovery curricula or alternative offline algorithms,
  further wind/noise curriculum or clean/noise balancing, or model-based
  control require fresh pre-registrations; event-focused nonlinear dynamics
  was added separately in experiment 0248
  ([`drone-event-dynamics.md`](drone-event-dynamics.md), mixed); do not tune on
  formal seeds.
- **One seed family, one target velocity, one collision radius.** Pilot and
  formal seeds are documented; do not tune geometry, velocity, limits, gains,
  rotation steps, or formal seeds on test.
- **Frozen `drone-v0.1` is untouched.** This task is outside the frozen
  benchmark and requires a future benchmark version for inclusion.
- Not a benchmark; do not mix with factory scores.

## Next

1. Report positive delay-augmented DAgger (0237), mixed wind result (0238),
   negative velocity-aware extrapolation result (0239), positive
   extrapolation-velocity coverage DAgger (0240), mixed noise-augmented
   coverage DAgger (0241), positive default offline recovery-flight-log
   control (0243), mixed offline recovery-flight-log velocity coverage (0244),
   mixed 2×-budget offline recovery-flight-log velocity coverage (0245), and
   negative/mixed reverse-weighted offline recovery coverage (0246), plus
   earlier 0234 coverage and mixed 0235/0236 results; do not retune
   0231–0246.
2. Noise-history/recurrent filtering, structured/alternative offline recovery
   algorithms, further wind/noise curricula or clean/noise balancing, or
   model-based control remain new pre-registrations; event-focused nonlinear
   dynamics was added separately in 0248 (mixed).
3. Future benchmark version (`drone-v0.2`) if promoted; do not modify frozen
   `drone-v0.1`.

## Version

`world.drone.moving-formation.v1` / 0.1.0. Not a frozen benchmark.
