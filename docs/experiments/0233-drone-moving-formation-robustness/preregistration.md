# Experiment 0233 — Geometry and target-velocity robustness of moving-formation local policy

- **Status:** preregistered
- **Date:** 2026-12-20
- **Type:** world #2 / learned moving-formation robustness audit
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_robustness.py`
- **CLI:** `python -m fabline drone-moving-formation-robustness`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0115, ADR 0116,
  experiments 0225–0226, 0231–0232

## Question

Does the shared 17-feature local-view moving-formation BC/DAgger policy trained
only on the default 0231 geometry and target velocity `(0.6, 0)` generalize
across corridor lane shifts, travel-span shifts, formation-radius shifts, and
target-velocity changes while preserving canonical collision safety and the
task-layer formation/corridor constraints? Where does it degrade: lane,
travel span, formation radius, target speed, or target direction?

## Pilot (disclosed)

Pilot eval seeds `520150–520169`; formal seeds `530150–530169` were not
inspected before this pre-registration. One local DAgger policy was trained on
the default moving-formation task exactly as 0232 primary (20 teacher episodes
seeds 31000–31019 + 2 × 20 DAgger episodes seeds 32000–32019 / 33000–33019;
17-feature local view, sensor range 60, shared 64×64 MLP max_iter 300,
collision radius 1; teacher rows 30,000 → final DAgger rows 176,500). Fixed
variants all keep corridor half-width 20, formation-radius max 11, rotation
steps 420, max 1,500 steps, and canonical collision radius 1:

- `default`: lane 40–60, start/target centers 24/60, formation radius 7–9,
  target velocity `(0.6, 0)`;
- `low_lane`: lane 20–30; `high_lane`: lane 70–80;
- `wide_travel`: start/target centers 18/66; `far_travel`: 14/70;
- `small_formation`: radius 4.5–6.0; `large_formation`: radius 8.5–9.5;
- `slow_target`: velocity `(0.3, 0)`; `fast_target`: `(1.2, 0)`;
- `reverse_target`: `(-0.6, 0)`; `vertical_target`: `(0, 0.3)`.

| Variant (520150–520169) | Teacher | Local BC | Local DAgger | Coll | Viol | Form viol | Corr viol | Min sep | Peak form rad | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 0.00 | 0.00 | 9.58 | 10.63 | 376.6 | 10.2621 |
| low_lane | 1.00 | 0.00 | 0.20 | 0.80 | 0.00 | 0.00 | 0.00 | 0.94 | 10.96 | 1200.5 | 2.2538 |
| high_lane | 1.00 | 0.00 | 0.75 | 0.25 | 0.00 | 0.00 | 0.00 | 0.95 | 10.95 | 988.9 | 7.7610 |
| wide_travel | 1.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 0.00 | 0.94 | 16.33 | 1306.0 | 0.3265 |
| far_travel | 1.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 0.00 | 0.94 | 23.09 | 1226.3 | 0.3813 |
| small_formation | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 0.00 | 0.00 | 3.96 | 7.17 | 381.6 | 10.2552 |
| large_formation | 1.00 | 0.00 | 0.60 | 0.40 | 0.20 | 0.20 | 0.00 | 0.95 | 11.48 | 800.9 | 6.2596 |
| slow_target | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 0.00 | 0.00 | 9.12 | 10.43 | 963.2 | 10.2628 |
| fast_target | 1.00 | 0.00 | 0.00 | 1.00 | 0.60 | 0.60 | 0.00 | 0.89 | 22.08 | 1030.5 | 0.1875 |
| reverse_target | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 6.13 | 10.85 | 1500.0 | 0.2419 |
| vertical_target | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 | 8.41 | 10.68 | 1500.0 | 0.2593 |

Pilot summary: mean BC 0.0000, mean DAgger 0.4136; 657.4 s; teacher 1.00
task/world success with 0 collisions/violations on every variant; independent
PD fails all variants (0.00 task, collisions 1.00), local BC fails all
variants. Local DAgger preserves default (`1.00`), small formation (`1.00`),
and slow target (`1.00`), but loses lane shifts (`low_lane` 0.20 / collisions
0.80; `high_lane` 0.75 / collisions 0.25), travel shifts (`wide_travel` and
`far_travel` 0.00 / collisions 1.00 / formation violations 1.00; peak 16.33 /
23.09), large formation (`0.60` / collisions 0.40 / formation violations 0.20
/ min sep 0.95), fast target (`0.00` / collisions 1.00 / formation violations
0.60), reverse target (0.00 task/world, 0 collisions/violations, timeout), and
vertical target (0.00 task/world, 0 collisions, corridor violations 1.00).
Small formation min sep 3.96 is slightly below the 4×radius gate. Pilot replay
default local DAgger seed 520150: 376 actions, exact hash
`ef3984520ca0f96f68cd1878bfc8f333501ba768df5135ce1161544dd20a2b8a`.
Pilot gates H1, H2, H3, H4, H9, H10, H11 pass; H5, H6, H7, H8 fail. Formal
design/gates are unchanged and formal seeds are fresh.

## Method

- Task contract `world.drone.moving-formation.v1` unchanged from 0231/0232:
  four drones swap to antipodal slots around a moving target formation;
  task-layer formation radius ≤11.0 and corridor band ±20 every tick including
  reset; canonical collision radius 1.0; task success = world success and no
  violation.
- Train one shared 17-feature local-view BC/DAgger policy on the default task:
  20 teacher episodes seeds 31000–31019 + 2 × 20 DAgger episodes seeds
  32000–32019 / 33000–33019; shared 64×64 MLP (StandardScaler, max_iter 300,
  random_state 0), sensor range 60; moving-slot teacher as in 0231.
- Evaluate independent PD, moving teacher, local BC, and local DAgger on all
  eleven variants over fresh formal seeds `530150–530169`.
- Replay local DAgger on `default` seed 530150; exact canonical state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails all | every variant task success ≤0.20, collisions ≥0.80 |
| H3 local BC weak | mean local BC success ≤0.20 across variants |
| H4 default preserved | default local DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H5 collision safety preserved | every variant local DAgger collisions ≤0.05, min sep ≥4 |
| H6 constraints preserved | every variant local DAgger formation violations ≤0.05, corridor violations ≤0.05 |
| H7 non-travel geometry generalizes | low/high lane and small/large formation local DAgger success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H8 target velocity generalizes | slow/fast/reverse/vertical target local DAgger success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H9 DAgger over BC | mean local DAgger success ≥ mean local BC +0.40 |
| H10 replay/hash | exact (local DAgger default seed 530150) |
| H11 cost | rows/episodes/variants/seconds reported |

## Freeze rule

- All gates pass: learned moving-formation policy transfers across the tested
  geometry/velocity shifts with safety/constraints preserved; no benchmark
  freeze.
- H1/H2 fail: task/baseline invalid on a variant; stop/report.
- H3–H9 fail: robustness claim differs; report grid honestly without test
  tuning.
- H10/H11 fail: determinism/reporting issue; fix before interpreting.
- Do not tune variants, geometry/velocity ranges, limits, model/DAgger budgets,
  features, or formal seeds on test; do not retune 0231/0232.

## Do not

- Add or remove variants after pilot or change gates on formal seeds.
- Change task contract/world defaults/canonical collision.
- Freeze a benchmark or touch frozen `drone-v0.1`.
- Mix drone and factory scores.
