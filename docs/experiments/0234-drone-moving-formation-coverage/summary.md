# Experiment 0234 — Geometry and target-velocity coverage DAgger for moving-formation policy

- **Status:** complete (**positive coverage recovery + held-out transfer**: all
  13 gates pass; coverage DAgger `1.00` on 14 of 15 variants and `0.95` on
  `large_formation` (0.05 formation violations, 0 collisions); mean coverage
  `0.9967` vs control `0.4733` and coverage BC `0.0233`; all four held-out
  variants `1.00`; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-20
- **Type:** world #2 / learned moving-formation coverage DAgger
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_coverage.py`
- **CLI:** `python -m fabline drone-moving-formation-coverage`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0048, RFC 0050, ADR 0067, ADR 0115–0118,
  experiments 0225–0227, 0231–0233

## Result in one paragraph

**Geometry and target-velocity coverage DAgger recovers the 0233 moving-formation
failures and transfers to held-out variants.** On fresh seeds 550150–550169,
coverage DAgger reaches **1.00 task/world success / 0 collisions / 0 violations**
on 14 of 15 variants and **0.95 task success** on `large_formation` (world
1.00, zero collisions, 0.05 formation violations, peak formation radius 11.01
vs limit 11.0, min sep 11.87), with min separation ≥5.80 across all variants.
All four held-out variants are **1.00** (`heldout_mid_lane`,
`heldout_medium_target`, `heldout_diagonal_target`, `heldout_low_lane_slow`).
Coverage mean is **0.9967** vs default-only control **0.4733** and coverage BC
**0.0233**; on the eight 0233-failing variants coverage mean is **0.99375** vs
control **0.21875** (+0.775). Teacher is 1.00 / 0 collisions / 0 violations on
all 15 variants; independent PD is 0.00 / collisions 1.00 on all. All 13 gates
pass; replay exact; frozen `drone-v0.1` untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `540150–540169`; formal seeds `550150–550169` were not
inspected before pre-registration. Task contract/constraints/teacher unchanged
from 0231–0233: formation radius ≤11, corridor band ±20 every tick including
reset, canonical collision radius 1, max 1,500 steps, rotation steps 420.

Training variants (all 11 0233 variants): `default`; `low_lane` lane 20–30;
`high_lane` 70–80; `wide_travel` centers 18/66; `far_travel` 14/70;
`small_formation` radius 4.5–6.0; `large_formation` 8.5–9.5; `slow_target`
velocity `(0.3,0)`; `fast_target` `(1.2,0)`; `reverse_target` `(-0.6,0)`;
`vertical_target` `(0,0.3)`. Held-out (excluded from training):
`heldout_mid_lane` lane 30–40; `heldout_medium_target` velocity `(0.8,0)`;
`heldout_diagonal_target` `(0.6,0.3)`; `heldout_low_lane_slow` lane 20–30 +
`(0.3,0)`.

Control: default-only 20 teacher + 2 × 20 DAgger episodes seeds
31000/32000/33000 (rows 30,000 → 176,500). Coverage: 66 teacher + 2 × 66 DAgger
episodes cycling across 11 training variants (6 episodes/variant/round), same
17-feature local view, sensor range 60, shared 64×64 MLP max_iter 300 (rows
98,844 → 442,260). Pilot 923.0 s.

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

Pilot summary: coverage mean 1.00 vs control 0.47 vs BC 0.03; on 0233-failing
variants coverage 1.00 vs control 0.19375. Teacher 1.00 / 0 collisions / 0
violations all 15 variants; independent 0.00 / collisions 1.00 all. Pilot replay
coverage DAgger default seed 540150: 376 actions, exact hash
`b2f71b1861972c56d6999a0d1dcb1cf9944a2e0314c607acd51f95e284646a6a`.
All 13 pilot gates passed; formal design/gates stayed unchanged and formal
seeds were fresh.

## Method

- Task contract `world.drone.moving-formation.v1` unchanged from 0231/0232:
  moving targets translate at constant velocity (RFC 0048); task-layer
  formation radius ≤11.0 and corridor band ±20 checked every tick including
  reset; canonical collision radius 1.0; task success = world success and no
  violation.
- Control policy: default variant only; 20 teacher episodes seeds 31000–31019
  + 2 × 20 DAgger episodes seeds 32000–32019 / 33000–33019.
- Coverage policy: 66 teacher episodes + 2 × 66 DAgger episodes cycling through
  the 11 training variants (6 episodes/variant/round), seeds 31000 / 32000 /
  33000; same 17-feature local view, sensor range 60, shared 64×64 MLP
  (StandardScaler, max_iter 300, random_state 0).
- Evaluate independent PD, teacher, control DAgger, coverage BC, and coverage
  DAgger on all 11 training and 4 held-out variants over fresh formal seeds
  `550150–550169`.
- Replay coverage DAgger default seed 550150; exact canonical state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 550150–550169)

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

- Teacher: 1.00 task/world success, 0 collisions, 0 formation/corridor
  violations on all 15 variants (min sep 9.996 except small 6.437 / large
  12.067; peak formation radius 10.023 except small 6.679 / large 10.600).
- Independent PD: 0.00 task/world success, collisions 1.00 on all 15 variants.
- Coverage BC: mean 0.0233 (0.25 on far_travel, 0.05 on wide_travel and
  small_formation, 0.00 elsewhere); DAgger is required.
- Coverage failures: only `large_formation` misses one seed in 20 (task 0.95,
  world 1.00, 0 collisions, formation violations 0.05, peak formation radius
  11.007 vs limit 11.0, min sep 11.87, score 10.2661); all other 14 variants
  1.00 with zero collisions/violations.
- Summary: coverage mean 0.9967 vs control mean 0.4733 vs coverage BC 0.0233;
  on the eight 0233-failing variants coverage mean 0.99375 vs control 0.21875
  (+0.775). Rows: control teacher 30,000 / final DAgger 176,500; coverage
  teacher 98,844 / final DAgger 442,260; training/eval 893.4 s.
- Replay exact: coverage DAgger default seed 550150, 375 actions, hash
  `b2e1918d79469e2aeae774acc751b3710a2e5d43279ec6deab2e39dd98d5caa5`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every training+heldout variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 0.00 / 0.00 / 0.00 / ≥6.44 |
| H2 independent fails all | every variant task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 default preserved | default coverage task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 |
| H4 seen travel recovered | wide/far travel coverage task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 |
| H5 seen lane/formation recovered | low/high lane and small/large formation coverage task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, 0.95–1.00 / 0.00 / 0.00–0.05 |
| H6 seen velocity recovered | slow/fast/reverse/vertical target coverage task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, all 1.00 / 0.00 / 0.00 / 0.00 |
| H7 held-out transfer | every held-out variant coverage task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, all 1.00 / 0.00 / 0.00 / 0.00 |
| H8 collision safety | every variant coverage collisions ≤0.05, min sep ≥4 | **pass**, 0.00 / ≥5.80 |
| H9 constraints preserved | every variant coverage formation/corridor violations ≤0.05 | **pass**, ≤0.05 / 0.00 |
| H10 coverage improves failures | mean coverage on 8 failing variants ≥ control +0.30 | **pass**, 0.99375 vs 0.21875 (+0.775) |
| H11 coverage over BC | mean coverage ≥ mean coverage BC +0.40 across 15 variants | **pass**, 0.9967 vs 0.0233 (+0.973) |
| H12 replay/hash | exact | **pass** |
| H13 cost | rows/episodes/variants/seconds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Coverage DAgger closes the 0233 geometry/velocity failures.** All eight
  0233-failing variants recover to 1.00 except one `large_formation` seed
  (0.95 task, world 1.00, 0.05 formation violation); collision safety and
  constraints hold everywhere (collisions 0.00, min sep ≥5.80, formation
  violations ≤0.05, corridor violations 0.00).
- **Held-out transfer succeeds.** Interpolated lane (`heldout_mid_lane`),
  interpolated speed (`heldout_medium_target`), diagonal direction
  (`heldout_diagonal_target`), and lane+speed combination
  (`heldout_low_lane_slow`) all reach 1.00 with zero collisions/violations,
  despite being excluded from training.
- **Default behavior is preserved and slightly improved on formal seeds.**
  Default coverage is 1.00 vs control 0.95 (control misses one seed); slow
  target and small formation also stay 1.00.
- **BC remains insufficient.** Coverage BC mean 0.0233 (max 0.25) even under
  the coverage curriculum; DAgger is essential.
- **One seed-level formation edge remains.** `large_formation` coverage hits
  0.95 task success due one seed peaking at formation radius 11.007 (limit
  11.0); this is within the pre-registered ≤0.05 violation gate and is reported
  honestly rather than retuned.
- **Scope:** this validates coverage within the 0233 geometry/velocity family
  plus four held-out combinations; it does not claim arbitrary new world
  mechanics, observation noise/delay robustness, or benchmark promotion.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report positive geometry/target-velocity coverage recovery and held-out
   transfer; do not retune 0234 or 0231–0233.
2. Moving-formation observation-noise or actuation-delay contracts/sweeps,
   velocity-aware observations/feedforward, or larger-scale robustness remain
   new pre-registrations.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- ADR: [`../../decisions/0118-drone-moving-formation-coverage.md`](../../decisions/0118-drone-moving-formation-coverage.md)
- RFCs: [`../../rfcs/0048-drone-moving-targets.md`](../../rfcs/0048-drone-moving-targets.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- Raw results: `results/drone-moving-formation-coverage/` (ignored)
