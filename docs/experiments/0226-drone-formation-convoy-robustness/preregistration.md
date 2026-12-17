# Experiment 0226 — Geometry-shift robustness of formation-convoy local policy

- **Status:** preregistered
- **Date:** 2026-12-17
- **Type:** world #2 / learned formation-convoy geometry-shift robustness
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy_robustness.py`
- **CLI:** `python -m fabline drone-formation-convoy-robustness`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0108, ADR 0109, ADR 0110,
  experiments 0222, 0224–0225

## Question

Does the shared 17-feature local-view DAgger formation-convoy policy trained
only on the default 0224 geometry generalize across corridor lane shifts,
travel-span shifts, and formation-radius shifts while preserving canonical
collision safety and the task-layer formation/corridor constraints? Where does
it degrade: lane, travel span, or formation radius?

## Pilot (disclosed)

Pilot eval seeds `370150–370169`; formal seeds `380150–380169` were not
inspected before this pre-registration. One local DAgger policy was trained on
default geometry exactly as 0225 (20 teacher + 2 × 20 DAgger episodes seeds
31000/32000/33000, 17-feature local view, sensor range 60, shared 64×64 MLP
max_iter 300, collision radius 1; rows 37,492 → 193,788; 538.1 s incl. 7
variants × 20 seeds eval). Fixed variants:

- `default`: lane y 40–60, centers 24/76, radius 7–9;
- `low_lane`: lane y 20–30; `high_lane`: lane y 70–80;
- `wide_travel`: centers 18/82; `far_travel`: centers 14/86;
- `small_formation`: radius 4.5–6.0; `large_formation`: radius 9.2–10.2.

All variants keep corridor half-width 20, formation-radius max 11, base angles
{0, π/4}, canonical collision radius 1.

| Variant | Teacher | Local BC | Local DAgger | DAgger coll | DAgger viol | DAgger min sep | DAgger steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| default | 1.00 | 0.05 | 1.00 | 0.00 | 0.00 | 8.87 | 466.8 |
| low_lane | 1.00 | 0.00 | 0.95 | 0.00 | 0.00 | 8.31 | 510.6 |
| high_lane | 1.00 | 0.00 | 1.00 | 0.00 | 0.00 | 8.20 | 468.8 |
| wide_travel | 1.00 | 0.00 | 0.55 | 0.00 | 0.45 | 7.70 | 532.4 |
| far_travel | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 7.20 | 870.9 |
| small_formation | 1.00 | 0.00 | 1.00 | 0.00 | 0.00 | 5.30 | 463.9 |
| large_formation | 1.00 | 0.00 | 1.00 | 0.00 | 0.00 | 11.15 | 468.1 |

Pilot summary: mean BC 0.0071, mean DAgger 0.7857. Independent PD fails all
variants (0.00 success / collisions 1.00); teacher is 1.00 with 0 collisions /
0 violations on all variants. Lane shifts and formation-radius shifts preserve
DAgger success/constraints; travel-span shifts keep cloud collisions at 0.00
and min sep ≥7.20 but break the formation-radius constraint: `wide_travel`
world success 1.00 / task 0.55 (formation violations 0.45, peak formation
radius 12.15), `far_travel` world success 0.75 / task 0.00 (formation
violations 1.00, final distance 1.52, peak 15.77). Pilot replay local DAgger
default seed 370150: 468 actions, exact. Gates H1–H5 and H7–H10 pass on pilot;
H6 constraints preserved fails due travel shifts. Formal seeded design/gates
are unchanged and formal seeds are fresh.

## Method

- Task contract `world.drone.formation-convoy.v1` unchanged from 0224;
  task-layer formation radius ≤11.0 and corridor band ±20 checked every tick
  including reset; canonical collision radius 1.0; task success = world success
  and no violation.
- Train one shared 17-feature local-view BC/DAgger policy on default geometry:
  20 teacher episodes seeds 31000–31019 + 2 × 20 DAgger episodes seeds
  32000–32019 / 33000–33019; shared 64×64 MLP (StandardScaler, max_iter 300,
  random_state 0), sensor range 60.
- Evaluate independent PD, teacher, local BC, and local DAgger on all seven
  variants over fresh formal seeds `380150–380169`.
- Replay local DAgger on `default` seed 380150; exact state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every variant task/world success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails all | every variant task success ≤0.20, collisions ≥0.80 |
| H3 local BC weak | mean local BC success ≤0.20 across variants |
| H4 default preserved | default local DAgger success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H5 collision safety preserved | every variant local DAgger collisions ≤0.05, min sep ≥4 |
| H6 constraints preserved | every variant local DAgger formation violations ≤0.05, corridor violations ≤0.05 |
| H7 non-travel generalizes | low/high lane and small/large formation success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H8 DAgger over BC | mean local DAgger success ≥ mean local BC +0.40 |
| H9 replay/hash | exact (local DAgger default seed 380150) |
| H10 cost | rows/episodes/variants/seconds reported |

## Freeze rule

- All gates pass: learned policy transfers across all tested geometry shifts
  with constraints preserved; no benchmark freeze.
- H1/H2 fail: task/baseline invalid on variant; stop/report.
- H3–H8 fail: robustness claim differs; report grid honestly without test
  tuning.
- H9/H10 fail: determinism/reporting issue; fix before interpreting.
- Do not tune variants, geometry ranges, limits, model/DAgger budgets, features,
  or formal seeds on test; do not retune 0225.

## Do not

- Add new variants after pilot or change gates on formal seeds.
- Change task contract/world defaults/canonical collision.
- Freeze a benchmark or touch frozen `drone-v0.1`.
- Mix drone and factory scores.
