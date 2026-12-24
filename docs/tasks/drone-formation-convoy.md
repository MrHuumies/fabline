# Task card — drone four-drone formation-convoy corridor

- **Task ID:** `world.drone.formation-convoy.v1`
- **Version:** 0.1.6
- **Status:** task audit positive (0224); formation-tracking teacher succeeds
  with zero collisions/violations; independent PD collides/dies; generic
  separation-aware policy fails formation/corridor constraints; hover/random
  fail; shared 17-feature local-view BC/DAgger positive (0225: task/world 1.00
  / 0 collisions / 0 violations / min sep 9.06; BC fails 0.05 success/0.40
  collisions); phase-aware 20-feature ablation gives no benefit; geometry
  robustness mixed (0226: lane/formation-radius shifts 0.90–1.00 success / 0
  collisions / 0 violations; travel shifts break formation constraint:
  wide_travel task 0.50, far_travel 0.00, zero collisions/min sep ≥5.60; H6
  fails, 9/10 gates pass); travel-span coverage DAgger positive (0227: 1.00
  task/world / 0 collisions / 0 violations / min sep ≥7.82 on all four
  training variants and three held-out travel shapes; control travel mean
  0.4833; coverage BC 0.00; all 10 gates pass); local observation-noise
  robustness mixed (0228: clean DAgger 1.00 at noise 0–0.02, 0.80 at 0.05, 0.05
  at 0.1, 0 at 0.2; noise-augmented BC/DAgger max-noise task 0.45/0.60 vs clean
  0.00 but H7/H8 all-level robust gates fail due collisions/violations, 8/10
  gates pass); 4-frame history-stack noise filtering negative/mixed (0229:
  stack BC/DAgger max-noise task 0.30/0.60 vs single 0.60/0.70, stack
  formation violations 0.40–0.70; H3–H6 fail, 4/8 gates pass); actuation-delay
  contract/sweep mixed (0230: teacher 1.00 through delay 25, breaks at 30;
  local DAgger 1.00 through 15, 0.90/violations 0.10 at 20, fails 25–30; local
  BC fails all; H6 fails, 8/9 gates pass); no benchmark freeze; frozen
  `drone-v0.1` untouched
- **Benchmark scope:** selected for frozen `drone-v0.2` (RFC 0054/ADR 0133/0134; frozen 2026-12-25, tag `drone-v0.2`; formal fresh block passes 9/9 gates)
- **World:** `drone` world #2 (2D point-mass, 4 drones, opt-in collision)
- **Owner:** FABLINE
- **Date:** 2026-12-17
- **RFC:** [`0046-drone-world.md`](../rfcs/0046-drone-world.md),
  [`0050-drone-collision.md`](../rfcs/0050-drone-collision.md),
  [`0052-drone-local-observation-noise.md`](../rfcs/0052-drone-local-observation-noise.md),
  [`0053-drone-actuation-delay.md`](../rfcs/0053-drone-actuation-delay.md)
- **ADR:** [`0114-drone-formation-convoy-delay.md`](../decisions/0114-drone-formation-convoy-delay.md),
  [`0113-drone-formation-convoy-noise-history.md`](../decisions/0113-drone-formation-convoy-noise-history.md),
  [`0112-drone-formation-convoy-noise.md`](../decisions/0112-drone-formation-convoy-noise.md),
  [`0111-drone-formation-convoy-coverage.md`](../decisions/0111-drone-formation-convoy-coverage.md),
  [`0110-drone-formation-convoy-robustness.md`](../decisions/0110-drone-formation-convoy-robustness.md),
  [`0109-drone-formation-convoy-local-bc.md`](../decisions/0109-drone-formation-convoy-local-bc.md),
  [`0108-drone-formation-convoy.md`](../decisions/0108-drone-formation-convoy.md),
  [`0103-drone-v01-freeze.md`](../decisions/0103-drone-v01-freeze.md),
  [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

Four drones start in a seeded diamond/cross formation on the left side of a
horizontal corridor and must translate to antipodal slots around a right-side
target center while maintaining a bounded formation radius and staying inside
the corridor band. Each drone's target is the opposite slot relative to the
target center, so independent straight-line paths converge and cross at the
midpoint; with opt-in canonical collision they collide and die. A slot-tracking
formation teacher rotates and translates the formation smoothly, preserving
the formation radius, corridor band, and separation margin with zero
collisions. A generic separation-aware policy avoids some collisions but
breaks the formation/corridor constraints.

## Contract

- 4 drones; 100×100 plane; no obstacles; max 1,500 steps; target radius 1.0;
  canonical `drone_collision_radius=1.0`; no new canonical state fields;
  default world behavior unchanged.
- Seeded state: lane center `y ~ U(40,60)`; formation radius `~ U(7,9)`;
  base angle in `{0, π/4}`; start center `(24, lane_y)`, target center
  `(76, lane_y)`; drones ordered around the formation at 90° spacing; each
  target is the antipodal slot around the target center; formal seeds
  340150–340169.
- Task-layer formation/corridor constraints checked every tick including
  reset:
  - formation radius (max distance of any drone to the formation centroid)
    `<= 11.0`;
  - every drone within corridor band `|y - lane_y| <= 20.0`.
- Task success = world success (all four alive and within target radius) and
  no formation/corridor violation; report separate formation/corridor
  violation rates, min pairwise separation, peak formation radius, steps,
  score, final distance.
- Policies: independent PD, generic separation-aware PD (`kp=0.2`, `kd=0.5`,
  avoid radius 25, repulsion 4.0, side gain 4.0, settle radius 5.0),
  formation-tracking teacher (`FormationConvoyPD`, 420-step smoothstep rotation
  and translation), hover, per-seed random.
- Replay metadata records collision radius, formation radius range/max, corridor
  half width, centers, gains, and rotation steps; canonical replay hash must
  match.

## Baselines

| Policy | Rule |
|---|---|
| independent | PD (`kp=0.2`, `kd=0.5`) to own target; no mutual avoidance/formation tracking |
| separation_aware | same PD + radial repulsion and right-hand side force within avoid radius 25, settle radius 5; no formation tracking |
| formation_teacher | smoothstep-track rotating/translating formation slots: center moves start→target over 420 steps, relative slot vectors rotate by π; same PD gains |
| hover | zero action |
| random | per-seed uniform random actions in [-1, 1] |

## Results — 0224

| Policy | Score | Task success | World success | Collisions | Violations | Formation viol | Corridor viol | Min min sep | Peak form radius | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.1086 | 0.00 | 0.00 | 1.00 | 0.45 | 0.45 | 0.00 | 0.32 | 17.27 | 99.7 |
| separation_aware | 2.8609 | 0.00 | 0.25 | 0.20 | 1.00 | 1.00 | 1.00 | 0.87 | 22.49 | 1358.3 |
| formation_teacher | **10.3714** | **1.00** | **1.00** | **0.00** | **0.00** | **0.00** | **0.00** | 9.43 | 8.85 | 468.8 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.09 | 8.85 | 1500.0 |
| random | -0.0071 | 0.00 | 0.00 | 0.25 | 1.00 | 1.00 | 0.75 | 0.04 | 46.62 | 1500.0 |

Formal fresh seeds 340150–340169; 100 episodes (20 seeds × 5 policies);
formation teacher mean min separation 10.54 (min 9.43), mean max formation
radius 7.98 (peak 8.85 vs limit 11.0), mean final distance 0.7211. Replay exact:
seed 340150, 470 actions, hash
`25c473f2ef062a16312c6f39d59a031f3544c7976a867fa91e73870265c910df`.

Pilot validation seeds 330150–330169 and stability slice 335150–335169 gave
the same pattern (teacher 1.00 / 0 collisions / 0 violations; independent
collisions 1.00; separation_aware task 0.00 / violations 1.00).

## Gates

| Gate | Threshold | 0224 |
|---|---|---|
| H1 collision active | independent collisions ≥0.80, success ≤0.20 | pass, 1.00 / 0.00 |
| H2 formation teacher success | task ≥0.80, world ≥0.80, collisions ≤0.05 | pass, 1.00 / 1.00 / 0.00 |
| H3 formation constraint | teacher formation/corridor violations ≤0.05 | pass, 0.00 / 0.00 |
| H4 formation gap | teacher ≥ independent +0.60 | pass, +1.00 |
| H5 hover/random fail | both task success ≤0.20 | pass, 0.00 / 0.00 |
| H6 teacher separation margin | min min sep ≥4 × collision radius | pass, 9.43 |
| H7 replay/hash | exact | pass |
| H8 cost | seeds/steps/radius/policies reported | pass |
| H9 avoidance fails task | separation_aware task ≤0.20, violations ≥0.80 | pass, 0.00 / 1.00 |

## Learned local baseline — 0225 (positive; phase ablation no gain)

Shared 17-feature local-view BC/DAgger (own state/target + other three drones'
relative positions/visibility within sensor range 60), trained under canonical
collision on 20 teacher episodes seeds 31000–31019 + 2 × 20 DAgger episodes
seeds 32000–32019 / 33000–33019; shared 64×64 MLP (StandardScaler, max_iter
300, random_state 0). Phase-aware ablation uses 20 features (17 local +
normalized `tick / max_steps` + target-center offset x/y) under the same
budget/seeds. Formal fresh seeds 360150–360169:

| Policy | Score | Task succ | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak form rad | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.1143 | 0.00 | 0.00 | 1.00 | 0.50 | 0.50 | 0.00 | 0.34 | 17.38 | 104.7 |
| teacher | 10.3711 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.31 | 8.89 | 468.8 |
| local BC | 0.6647 | 0.05 | 0.05 | 0.40 | 0.95 | 0.90 | 0.95 | 0.93 | 50.89 | 1448.8 |
| local DAgger | **10.3714** | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.06 | 8.96 | 467.3 |
| phase BC | 0.1378 | 0.00 | 0.00 | 0.90 | 1.00 | 1.00 | 1.00 | 0.012 | 60.20 | 1409.6 |
| phase DAgger | 10.3711 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 8.59 | 8.90 | 471.3 |

Hover (0.00 score/success) and random (0.0082 / 0.00 task, collisions 0.35,
violations 0.95) also fail. Local DAgger round 1 min sep 7.12 → round 2 9.06
(rows 156,496 → 193,788); phase round 1 8.75 → round 2 8.59 (rows 155,488 →
193,076). Rows: local teacher 37,492/final 193,788; phase teacher 37,492/final
193,076; training/eval 272.5 s. Replay exact: local DAgger seed 360150, 468
actions, hash
`6b2ef666fc0aa3e52751300faef8838ff3d666826c1602aa4f983feb71d09a46`. All 12
0225 gates pass; `positive = true`; phase-aware features give no benefit over
local view; no benchmark freeze.

## Geometry robustness — 0226 (mixed)

One local DAgger policy trained only on default geometry was evaluated on
seven fixed variants over fresh seeds 380150–380169:

| Variant | Teacher | Local BC | Local DAgger | Coll | Viol | Min sep | Peak form rad | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| default | 1.00 | 0.10 | **1.00** | 0.00 | 0.00 | 9.24 | 9.13 | 467.1 |
| low_lane | 1.00 | 0.00 | **0.90** | 0.00 | 0.00 | 8.58 | 10.10 | 562.6 |
| high_lane | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 8.61 | 9.57 | 469.8 |
| wide_travel | 1.00 | 0.00 | **0.50** | 0.00 | 0.50 | 7.82 | 12.53 | 524.6 |
| far_travel | 1.00 | 0.00 | **0.00** | 0.00 | 1.00 | 7.27 | 16.16 | 997.9 |
| small_formation | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 5.60 | 6.31 | 465.9 |
| large_formation | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 11.19 | 10.64 | 468.2 |

Lane and formation-radius shifts transfer with zero collisions/violations
(low_lane 0.90; others 1.00). Travel shifts preserve collision safety (0
collisions, min sep ≥7.27) but break the formation-radius constraint:
`wide_travel` world 1.00/task 0.50 (formation violations 0.50, peak 12.53);
`far_travel` world 0.60/task 0.00 (formation violations 1.00, peak 16.16,
final distance 2.01). Independent PD fails all variants (0.00 / collisions
1.00); teacher 1.00 / 0 collisions / 0 violations all; mean BC 0.0143; mean
DAgger 0.7714. H1–H5 and H7–H10 pass; **H6 constraints preserved fails**;
`positive = false`; 9/10 gates. Rows 37,492 → 193,788; training/eval 538.7 s;
replay exact: default seed 380150, 469 actions, hash
`5c5896235dfc9b479340b5e99b992ccbf877bd3e7f7e12cf5e480240f46455c6`. No
retuning; no benchmark freeze.

## Travel-span coverage — 0227 (positive)

Control policy trained on default geometry only (20 teacher + 2 × 20 DAgger
episodes, rows 37,492 → 193,788). Coverage policy trained across four travel
variants (`default` 24/76, `short_travel` 30/70, `wide_travel` 18/82,
`far_travel` 14/86; 48 teacher + 2 × 48 DAgger episodes, rows 90,224 →
470,028), same 17-feature local view, sensor range 60, 64×64 MLP max_iter 300.
Evaluated on fresh seeds 400150–400169 across the four training variants plus
three held-out travel shapes (`heldout_span58` 21/79, `heldout_offset64` 20/84,
`heldout_very_far` 10/90):

| Variant | Split | Control DAgger | Coverage BC | Coverage DAgger | Coll | Viol | Min sep | Peak form rad | Steps |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| default | train | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.11 | 9.01 | 476.1 |
| short_travel | train | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 8.90 | 9.17 | 470.4 |
| wide_travel | train | 0.45 | 0.00 | **1.00** | 0.00 | 0.00 | 9.31 | 8.97 | 478.8 |
| far_travel | train | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 8.89 | 8.91 | 481.8 |
| heldout_span58 | heldout | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.14 | 9.00 | 478.1 |
| heldout_offset64 | heldout | 0.35 | 0.00 | **1.00** | 0.00 | 0.00 | 8.08 | 8.89 | 484.8 |
| heldout_very_far | heldout | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 7.82 | 9.30 | 489.0 |

Coverage DAgger reaches 1.00 on all four training variants and all three
held-out travel shapes with zero collisions/violations, min sep ≥7.82, peak
formation radius ≤9.30; teacher 1.00 / 0 / 0 all variants; independent PD 0.00
/ collisions 1.00; coverage BC mean 0.00; coverage travel mean 1.00 vs control
travel mean 0.4833 (+0.5167). All 10 gates pass; `positive = true`; rows/time
682.5 s; replay exact: coverage default seed 400150, 480 actions, hash
`af6d9c947e89a686d4464b6a9e73eef0ce8fa4fb62b49021fcb5a013f178fbdb`. No
benchmark freeze.

## Local observation noise — 0228 (mixed)

RFC 0052 adds deterministic Gaussian noise seeded by `(seed, tick, 0x5EED)` on
the 13 continuous channels of the 17-feature local view, scaled by
`noise_scale` in world-position units; binary alive/visible channels unchanged;
no canonical state change. Clean control trained at noise 0 with 20 teacher +
2 × 20 DAgger episodes (rows37,492→193,788); noise-augmented condition trained
with 48 teacher + 2 × 48 DAgger episodes cycling noise `{0,0.05,0.1,0.2}`
(rows89,972→370,708); MLP64×64 max_iter300, sensor range60, collision radius1.
Formal fresh seeds420150–420169 task success by noise level:
| Noise | Clean BC | Clean DAgger | Noisy BC | Noisy DAgger |
|---:|---:|---:|---:|---:|
| 0.00 | 0.00 | **1.00** | **0.90** | 0.50 |
| 0.02 | 0.00 | **1.00** | **0.85** | 0.50 |
| 0.05 | 0.00 | **0.80** | **0.80** | 0.55 |
| 0.10 | 0.00 | 0.05 | **0.55** | 0.55 |
| 0.20 | 0.00 | 0.00 | **0.45** | **0.60** |

Noisy BC across levels: world 0.90/0.85/0.80/0.55/0.45; collisions
0.05/0.05/0.15/0.35/0.20; violations 0.10/0.15/0.20/0.45/0.55. Noisy DAgger:
world 0.75/0.75/0.85/0.85/0.70; collisions 0.25/0.25/0.15/0.15/0.30;
violations 0.50/0.50/0.45/0.45/0.40. Teacher reference 1.00/1.00/0
collisions/0 violations/min sep9.28; independent PD0/0/collisions1.00. H1–H6
and H9–H10 pass; **H7 noisy BC robust and H8 noisy DAgger robust fail**;
`positive=false`; 8/10 gates. Rows/time541.1 s; replay exact: noisy DAgger
noise0.2 seed420150,543 actions,hash
`03eb00eed13fbcb1d3afa53c0872c0d6dfe91271826d91ccc6bd1f31abc2ff07`. No
retuning; no benchmark freeze.

## Noise-history filtering — 0229 (negative/mixed)

Fixed 4-frame per-drone noisy-observation FIFO stack (68 features, initial frame
repeated4x, reset at tick0) vs single-frame window1 (17 features) under RFC0052
noise; both conditions 48 teacher +2 ×48 DAgger episodes, same 64×64 MLP,
sensor range60, collision radius1, train noise {0,0.05,0.1,0.2}, eval noise
{0,0.02,0.05,0.1,0.2}. Formal fresh seeds440150–440169 task success:

| Noise | Single BC | Single DAgger | Stack BC | Stack DAgger |
|---:|---:|---:|---:|---:|
| 0.00 | 0.75 | 0.65 | 0.55 | 0.40 |
| 0.02 | 0.90 | 0.65 | 0.50 | 0.40 |
| 0.05 | 0.85 | 0.65 | 0.50 | 0.40 |
| 0.10 | 0.75 | 0.65 | 0.50 | 0.40 |
| 0.20 | 0.60 | 0.70 | 0.30 | 0.60 |

Stack BC collisions 0.45–0.55, violations 0.45–0.70, min sep down to0.003 at
0.2. Stack DAgger collisions0.10 at every level, corridor violations0.00,
world success0.90, but formation violations0.40–0.60 (peak formation radius
25–27 vs limit11) cap task success at0.40–0.60. At max noise stack BC0.30 vs
single BC0.60; stack DAgger0.60 vs single DAgger0.70: H3/H4 fail; H5/H6 stack
robust gates fail. H1/H2/H7/H8 pass; 4/8 gates; `positive=false`. Teacher
reference1.00/1.00/0 collisions/0 violations/min sep9.64/peak8.88; independent
PD0.00/collisions1.00. Rows single89,972→370,708; stack89,972→472,828;
training/eval342.9 s; replay exact: stack DAgger noise0.2 seed440150,440
actions,hash
`61dd5617b2d140c45ab25b2eb0af9321a757813bf05b867c1ecd45a3b9bbeeba`. No
retuning; history filtering closed negative at this budget; no benchmark
freeze.

## Actuation delay — 0230 (mixed)

RFC 0053 deterministic per-drone FIFO action queue: initial `delay_steps` zero
`(4,2)` actions; each tick oldest queued action applied to world step, requested
action appended; zero delay immediate; applied actions logged in replay with
`delay_steps` metadata; canonical state unchanged. Clean local BC/DAgger trained
at delay0 with 20 teacher +2 ×20 DAgger episodes (rows37,492→193,788),64×64
MLP, sensor range60, collision radius1; formal fresh seeds460150–460169 delays
`{0,1,2,3,5,8,10,12,15,20,25,30}`.

| Delay | Teacher | Local BC | Local DAgger | DAgger coll | DAgger viol | DAgger min sep | DAgger peak rad |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.27 | 9.13 |
| 1 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.28 | 9.13 |
| 2 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.29 | 9.13 |
| 3 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.29 | 9.12 |
| 5 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.30 | 9.12 |
| 8 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.30 | 9.17 |
| 10 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.24 | 9.29 |
| 12 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.21 | 9.62 |
| 15 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.31 | 10.17 |
| 20 | 1.00 | 0.00 | **0.90** | 0.00 | 0.10 | 5.64 | 11.15 |
| 25 | 1.00 | 0.00 | 0.00 | 0.10 | 0.95 | 0.73 | 22.96 |
| 30 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 0.11 | 39.04 |

Teacher stays 1.00/0 collisions/0 violations through delay25 (min sep9.67/peak
9.04), breaks at30 (task0/violations0.95/peak12.78). Local DAgger 1.00/0/0
through15; at20 world1.00/task0.90/violations0.10 (peak11.15>11), failing H6
robust through delay20; fails25–30. Local BC0 all delays (collisions0.20–0.60,
violations0.95–1.00); independent PD0/collisions1.00; hover/random0. H1–H5 and
H7–H9 pass; **H6 fails**; 8/9 gates; `positive=false`. Rows/time700.1 s;
replay exact: local DAgger delay20 seed460150,461 actions,hash
`ed5f0ed5d1fe0436406db0932de69f6bc5a0d09bc14ce929f7a4b399b0587e9c`. No
retuning; no benchmark freeze.

## Known pitfalls

- **Formation constraint is task-layer, not canonical physics.** No new
  canonical state or formation mechanic; formation radius and corridor band are
  computed by the task-layer evaluator every tick including reset.
- **Generic separation-aware avoidance fails the formation task.** It reaches
  world success in 0.25 of formal episodes but violates formation radius and
  corridor band in 1.00 of episodes (peak formation radius 22.49); do not
  confuse collision avoidance with formation convoy control.
- **BC fails; DAgger is required for the formation baseline.** Local BC has
  0.05 task success / 0.40 collisions / 0.95 violations; two DAgger rounds
  reach teacher parity with zero collisions/violations and min sep 9.06.
- **Phase-aware extra features give no benefit.** Adding normalized tick and
  target-center offsets (20 features) also reaches 1.00 but is not better
  (min sep 8.59, 471.3 steps, score 10.3711 vs local 9.06/467.3/10.3714);
  keep the plain 17-feature local view as primary. Do not claim a feature gain.
- **Geometry robustness is mixed; travel coverage fixes travel spans only.**
  Lane and formation-radius shifts stay 0.90–1.00 with zero collisions/violations
  (0226), while travel-span shifts break the formation-radius constraint
  (`wide_travel` task 0.50, `far_travel` 0.00; peak 16.16). Travel-span coverage
  DAgger (0227) recovers all four training variants and transfers to three
  held-out travel shapes at 1.00/0 violations; scope is the travel-span family,
  not arbitrary geometry transfer. Do not retune 0225–0227 on formal seeds.
- **Local observation noise is only partially recovered by 0228; 4-frame
  history stacking fails 0229.** Clean DAgger degrades sharply above noise
  ~0.02–0.05; noise-augmented 48-episode BC/DAgger improve max-noise task
  success to 0.45/0.60 but remain collisions and formation/corridor violations.
  Fixed 4-frame history stack is negative at matched budget: stack BC/DAgger
  max-noise task 0.30/0.60 vs single 0.60/0.70, with stack formation violations
  0.40–0.70. Do not tune window, noise levels, budgets, gates, or formal seeds.
- **Actuation delay tolerance is mixed.** Teacher tolerates delays through 25
  and breaks at 30; local DAgger is clean through 15, marginal at 20 (0.90
  task, 0.10 formation violations), fails 25–30. RFC 0053 contract deterministic
  and replay exact; do not tune delays/budgets/gates/formal seeds.
- **One seed family, one collision radius.** Pilot/formal seeds are documented
  (`350150–350169`, `370150–370169`, `390150–390169`, `410150–410169`,
  `430150–430169`, `450150–450169` validation; `360150–360169`,
  `380150–380169`, `400150–400169`, `420150–420169`, `440150–440169`,
  `460150–460169` formal); do not tune geometry, limits, gains, rotation steps,
  budgets, features, or formal seeds on test.
- **Frozen `drone-v0.1` is untouched.** This task is outside the frozen
  benchmark and requires a future benchmark version for inclusion.
- Not a benchmark; do not mix with factory scores.

## Next

1. Report positive local-view baseline, neutral/negative phase-aware ablation,
   mixed travel-shift robustness, positive travel-span coverage, mixed
   observation-noise robustness, negative history filtering, and mixed
   actuation-delay tolerance; do not retune 0225–0230.
2. Delay-aware training/compensation, recurrent/GRU or explicit noise
   filtering, broader noise curriculum, or moving formation task only with a
   new pre-registration on fresh seeds.
3. Future benchmark version (`drone-v0.2`) if promoted; do not modify frozen
   `drone-v0.1`.

## Version

`world.drone.formation-convoy.v1` / 0.1.6. Not a frozen benchmark.
