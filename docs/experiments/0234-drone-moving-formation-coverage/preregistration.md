# Experiment 0234 — Geometry and target-velocity coverage DAgger for moving-formation policy

- **Status:** preregistered
- **Date:** 2026-12-20
- **Type:** world #2 / learned moving-formation coverage DAgger
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_coverage.py`
- **CLI:** `python -m fabline drone-moving-formation-coverage`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0048, RFC 0050, ADR 0067, ADR 0115–0117,
  experiments 0225–0227, 0231–0233

## Question

Can coverage DAgger trained across the eleven 0233 geometry and
target-velocity variants recover the 0233 lane, travel, formation-radius, and
target-velocity failures while preserving default behavior, canonical collision
safety, and task constraints? Does the coverage policy transfer to held-out
interpolated, combination, and diagonal target-velocity variants?

## Pilot (disclosed)

Pilot eval seeds `540150–540169`; formal seeds `550150–550169` were not
inspected before this pre-registration. Task contract/constraints/teacher
unchanged from 0231–0233: four drones swap to antipodal slots around a moving
target formation; formation radius ≤11, corridor band ±20 every tick including
reset, canonical collision radius 1, max 1,500 steps, rotation steps 420.

Training variants (all 11 0233 variants): `default`; `low_lane` lane 20–30;
`high_lane` lane 70–80; `wide_travel` centers 18/66; `far_travel` centers
14/70; `small_formation` radius 4.5–6.0; `large_formation` radius 8.5–9.5;
`slow_target` velocity `(0.3,0)`; `fast_target` `(1.2,0)`; `reverse_target`
`(-0.6,0)`; `vertical_target` `(0,0.3)`.

Held-out variants (4, excluded from training):
- `heldout_mid_lane`: lane 30–40, default velocity `(0.6,0)`;
- `heldout_medium_target`: default lane, velocity `(0.8,0)`;
- `heldout_diagonal_target`: default lane, velocity `(0.6,0.3)`;
- `heldout_low_lane_slow`: lane 20–30, velocity `(0.3,0)`.

Control policy: default variant only, 20 teacher + 2 × 20 DAgger episodes
seeds 31000/32000/33000 (rows 30,000 → 176,500). Coverage policy: 66 teacher
+ 2 × 66 DAgger episodes cycling across the 11 training variants (6 episodes
per variant per round), same 17-feature local view, sensor range 60, shared
64×64 MLP max_iter 300 (rows 98,844 → 442,260). Pilot 923.0 s.

| Variant (540150–540169) | Split | Control | Coverage BC | Coverage | Coll | Viol | Min sep | Peak form rad | Steps | Score |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | train | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 10.13 | 10.13 | 404.2 | 10.2613 |
| low_lane | train | 0.25 | 0.00 | **1.00** | 0.00 | 0.00 | 10.14 | 10.09 | 467.9 | 10.2623 |
| high_lane | train | 0.70 | 0.00 | **1.00** | 0.00 | 0.00 | 9.98 | 10.29 | 378.1 | 10.2613 |
| wide_travel | train | 0.00 | 0.10 | **1.00** | 0.00 | 0.00 | 10.14 | 9.86 | 385.6 | 10.3430 |
| far_travel | train | 0.00 | 0.35 | **1.00** | 0.00 | 0.00 | 9.71 | 9.71 | 439.1 | 10.3984 |
| small_formation | train | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 6.00 | 6.94 | 373.2 | 10.2552 |
| large_formation | train | 0.60 | 0.00 | **1.00** | 0.00 | 0.00 | 12.01 | 10.93 | 481.7 | 10.2659 |
| slow_target | train | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 10.11 | 10.20 | 415.1 | 10.2614 |
| fast_target | train | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 10.16 | 9.92 | 379.8 | 10.2614 |
| reverse_target | train | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 10.02 | 10.16 | 452.9 | 10.2625 |
| vertical_target | train | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 10.12 | 10.22 | 484.6 | 10.2627 |
| heldout_mid_lane | heldout | 0.75 | 0.00 | **1.00** | 0.00 | 0.00 | 10.14 | 10.10 | 419.9 | 10.2615 |
| heldout_medium_target | heldout | 0.75 | 0.00 | **1.00** | 0.00 | 0.00 | 10.14 | 10.07 | 382.7 | 10.2611 |
| heldout_diagonal_target | heldout | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 10.14 | 10.23 | 484.9 | 10.2627 |
| heldout_low_lane_slow | heldout | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 10.13 | 10.13 | 480.9 | 10.2625 |

Pilot summary: coverage mean 1.00 vs control mean 0.47 vs coverage BC 0.03;
on the eight 0233-failing variants coverage mean 1.00 vs control mean 0.19375.
Teacher 1.00 / 0 collisions / 0 violations all 15 variants; independent PD
0.00 / collisions 1.00 all 15. Pilot replay coverage DAgger default seed
540150: 376 actions, exact hash
`b2f71b1861972c56d6999a0d1dcb1cf9944a2e0314c607acd51f95e284646a6a`.
All 13 pilot gates pass. Formal design/gates are unchanged and formal seeds
are fresh.

## Method

- Task contract `world.drone.moving-formation.v1` unchanged from 0231/0232;
  task-layer formation radius ≤11.0 and corridor band ±20 every tick including
  reset; canonical collision radius 1.0; task success = world success and no
  violation.
- Control policy: default variant only; 20 teacher episodes seeds 31000–31019
  + 2 × 20 DAgger episodes seeds 32000–32019 / 33000–33019.
- Coverage policy: 66 teacher episodes + 2 × 66 DAgger episodes cycling through
  the 11 training variants (6 episodes per variant per round), seeds 31000 /
  32000 / 33000; same 17-feature local view, sensor range 60, shared 64×64 MLP
  (StandardScaler, max_iter 300, random_state 0).
- Evaluate independent PD, moving teacher, control DAgger, coverage BC, and
  coverage DAgger on all 11 training and 4 held-out variants over fresh formal
  seeds `550150–550169`.
- Replay: coverage DAgger on default variant seed 550150; exact canonical state
  hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every training+heldout variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails all | every variant task success ≤0.20, collisions ≥0.80 |
| H3 default preserved | default coverage DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H4 seen travel recovered | wide/far travel coverage DAgger task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H5 seen lane/formation recovered | low/high lane and small/large formation coverage DAgger task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H6 seen velocity recovered | slow/fast/reverse/vertical target coverage DAgger task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H7 held-out transfer | every held-out variant coverage DAgger task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H8 collision safety | every variant coverage DAgger collisions ≤0.05, min sep ≥4 |
| H9 constraints preserved | every variant coverage DAgger formation/corridor violations ≤0.05 |
| H10 coverage improves failures | mean coverage DAgger on the 8 0233-failing variants ≥ mean control DAgger +0.30 |
| H11 coverage over BC | mean coverage DAgger ≥ mean coverage BC +0.40 across all 15 variants |
| H12 replay/hash | exact (coverage DAgger default seed 550150) |
| H13 cost | rows/episodes/variants/seconds reported |

## Freeze rule

- All gates pass: coverage DAgger recovers seen 0233 failures and transfers to
  held-out variants with safety/constraints preserved; no benchmark freeze.
- H1/H2 fail: task/baseline invalid on a variant; stop/report.
- H3–H11 fail: recovery/transfer claim differs; report grid honestly without
  test tuning.
- H12/H13 fail: determinism/reporting issue; fix before interpreting.
- Do not tune variants, held-out definitions, task limits, teacher parameters,
  features, model/DAgger budgets, or formal seeds on test; do not retune
  0231–0233.

## Do not

- Add held-out definitions or change gates after pilot.
- Change canonical collision/world defaults or frozen `drone-v0.1`.
- Freeze a benchmark or mix drone/factory scores.
