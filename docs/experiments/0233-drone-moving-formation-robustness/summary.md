# Experiment 0233 — Geometry and target-velocity robustness of moving-formation local policy

- **Status:** complete (**mixed/negative robustness audit**: H5–H8 fail, 7 of
  11 gates pass; local DAgger preserves default/small-formation/slow-target but
  degrades on lane, travel, large-formation, and fast/reverse/vertical target
  shifts; no retuning; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-20
- **Type:** world #2 / learned moving-formation robustness audit
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_robustness.py`
- **CLI:** `python -m fabline drone-moving-formation-robustness`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0048, RFC 0050, ADR 0067, ADR 0115, ADR 0116,
  ADR 0117, experiments 0225–0226, 0231–0232

## Result in one paragraph

**The 0232 shared local-view moving-formation DAgger policy is brittle outside
its training geometry and target velocity.** On fresh seeds 530150–530169,
local DAgger preserves the default (`1.00` task/world success / 0 collisions /
0 violations / min sep 9.68 / score 10.2619), small formation (`1.00` / 0
collisions / 0 violations / score 10.2551), and slow target `(0.3,0)` (`1.00`
/ 0 / 0 / score 10.2626), but degrades on every lane, travel, large-formation,
and remaining target-velocity variant. Lane shifts lose collisions (`low_lane`
0.15 success / 0.85 collisions; `high_lane` 0.70 / 0.30 collisions); travel
shifts fail both collision safety and formation constraints (`wide_travel`
0.00 / world 0.15 / 0.85 collisions / 1.00 formation violations / peak 16.28;
`far_travel` 0.00 / 1.00 collisions / 1.00 formation violations / peak 22.94);
`large_formation` is 0.65 / 0.35 collisions / 0.15 formation violations;
`fast_target` is 0.00 / 1.00 collisions / 0.40 formation violations;
`reverse_target` times out at 0.00 with no collisions/violations; and
`vertical_target` is 0.00 with 1.00 corridor violations (no collisions).
Mean local BC success is 0.0000; mean local DAgger success is 0.4091. The
scripted teacher is 1.00 task/world success with 0 collisions/violations on all
eleven variants; independent PD fails all (0.00 / collisions 1.00). H5–H8 fail;
7 of 11 gates pass; `positive = false`; result not retuned; no benchmark
freeze.

## Pilot (disclosed)

Pilot eval seeds `520150–520169`; formal seeds `530150–530169` were not
inspected before pre-registration. One local DAgger policy was trained on the
default moving-formation task exactly as 0232 primary: 20 teacher episodes
seeds 31000–31019 + 2 × 20 DAgger episodes seeds 32000–32019 / 33000–33019;
17-feature local view, sensor range 60, shared 64×64 MLP (StandardScaler,
max_iter 300, random_state 0), collision radius 1; rows teacher 30,000 →
final DAgger 176,500. Variants keep corridor half-width 20, formation-radius
max 11, canonical collision radius 1, rotation steps 420, max steps 1,500:

- `default`: lane 40–60, start/target 24/60, radius 7–9, velocity `(0.6,0)`;
- `low_lane`: lane 20–30; `high_lane`: 70–80;
- `wide_travel`: centers 18/66; `far_travel`: 14/70;
- `small_formation`: radius 4.5–6.0; `large_formation`: 8.5–9.5;
- `slow_target`: `(0.3,0)`; `fast_target`: `(1.2,0)`;
- `reverse_target`: `(-0.6,0)`; `vertical_target`: `(0,0.3)`.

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

Pilot summary: mean BC 0.0000, mean DAgger 0.4136; 657.4 s; teacher 1.00 with
0 collisions/violations all variants; independent 0.00 / collisions 1.00 all
variants. Pilot replay default local DAgger seed 520150: 376 actions, exact
hash `ef3984520ca0f96f68cd1878bfc8f333501ba768df5135ce1161544dd20a2b8a`.
Pilot gates H1, H2, H3, H4, H9, H10, H11 pass; H5, H6, H7, H8 fail. Formal
design/gates stayed unchanged and formal seeds were fresh.

## Method

- Task contract `world.drone.moving-formation.v1` unchanged from 0231/0232:
  moving targets translate at constant velocity (RFC 0048); task-layer
  formation radius `<=11.0` and corridor band `|y-lane_y|<=20` checked every
  tick including reset; canonical collision radius 1.0; task success = world
  success and no violation.
- Train one shared 17-feature local-view BC/DAgger policy on default geometry:
  20 teacher episodes seeds 31000–31019 + 2 × 20 DAgger episodes seeds
  32000–32019 / 33000–33019; shared 64×64 MLP (StandardScaler, max_iter 300,
  random_state 0), sensor range 60; moving-slot teacher from 0231.
- Evaluate independent PD, teacher, local BC, and local DAgger on all eleven
  fixed variants over fresh formal seeds `530150–530169`.
- Replay local DAgger on `default` seed 530150; exact canonical state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 530150–530169)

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

- Independent PD: 0.00 task/world success and collisions 1.00 on all eleven
  variants (min sep 0.32–0.40; formation violations 0.00–0.30; corridor
  violations 0.00).
- Teacher: 1.00 task/world success, 0 collisions/violations on all variants
  (min sep 9.99 except small 6.43 / large 12.06; peak formation radius 9.93
  except small 6.61 / large 10.56; steps 372–376; score 10.2612–10.3985).
- Local BC: 0.00 task success on all eleven variants; collisions 0.65–1.00;
  peak formation radius 60.38–78.18.
- Local DAgger: default/small_formation/slow_target 1.00 with zero
  collisions/violations; `low_lane` 0.15 / 0.85 collisions; `high_lane` 0.70 /
  0.30 collisions; `wide_travel` 0.00 task / world 0.15 / 0.85 collisions /
  1.00 formation violations / peak 16.28; `far_travel` 0.00 / 1.00 collisions /
  1.00 formation violations / peak 22.94; `large_formation` 0.65 / 0.35
  collisions / 0.15 formation violations / peak 11.47; `fast_target` 0.00 /
  1.00 collisions / 0.40 formation violations / peak 21.78;
  `reverse_target` 0.00 / no collisions/violations / timeout at 1500 steps;
  `vertical_target` 0.00 / no collisions / 1.00 corridor violations / timeout.
- Summary: mean BC 0.0000, mean DAgger 0.4091; rows teacher 30,000 / DAgger
  176,500; variants 11; eval seeds 20; training/eval 642.2 s.
- Replay exact: local DAgger default seed 530150, 378 actions, hash
  `c021af558019d92d89d4445bf2c409d6fba0719d87ca2b05cc8d6daee01992f2`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 0.00 / 0.00 / 0.00 / ≥6.43 |
| H2 independent fails all | every variant task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 local BC weak | mean local BC success ≤0.20 | **pass**, 0.0000 |
| H4 default preserved | default DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 |
| H5 collision safety preserved | every variant DAgger collisions ≤0.05, min sep ≥4 | **fail**, low_lane 0.85, high_lane 0.30, wide_travel 0.85, far_travel 1.00, large_formation 0.35, fast_target 1.00 |
| H6 constraints preserved | every variant DAgger formation/corridor violations ≤0.05 | **fail**, wide_travel/far_travel formation 1.00, large_formation 0.15, fast_target 0.40, vertical_target corridor 1.00 |
| H7 non-travel geometry generalizes | low/high lane and small/large formation success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **fail**, low_lane 0.15, high_lane 0.70, large_formation 0.65; only small_formation 1.00 |
| H8 target velocity generalizes | slow/fast/reverse/vertical success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **fail**, only slow_target 1.00; fast/reverse/vertical 0.00 |
| H9 DAgger over BC | mean DAgger ≥ mean BC +0.40 | **pass**, 0.4091 vs 0.0000 (+0.4091) |
| H10 replay/hash | exact | **pass** |
| H11 cost | rows/episodes/variants/seconds reported | **pass** |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **The local-view policy does not generalize across geometry and target
  velocity shifts at this budget.** Only default, small formation, and slow
  target retain 1.00 success with zero collisions/violations; every other
  variant degrades in task success, collision safety, constraints, or timeout.
- **Lane shifts change collision behavior.** `low_lane`/`high_lane` remain
  constraint-clean but collide 0.85/0.30, showing the policy's learned
  closed-loop avoidance does not transfer to shifted lanes; absolute y shifts
  move it off the trained state distribution.
- **Travel and large-formation shifts break both collision and formation
  discipline.** Travel shifts collide 0.85–1.00, violate formation bounds
  1.00 (peak 16.28/22.94 vs limit 11), and drift to final distance 2.71/2.88;
  large formation reaches 0.65 with 0.35 collisions and 0.15 formation
  violations. Small formation transfers (1.00, min sep 4.76, peak 6.98).
- **Target-velocity shifts are not handled.** The 17-feature local view has no
  target-velocity channel; fast targets collide 1.00 with 0.40 formation
  violations, reverse targets time out at 0.00 with no collision/violation,
  and vertical targets time out at 0.00 with 1.00 corridor violations. Only
  half-speed `(0.3,0)` transfers (1.00). This is a representation/regime
  limitation, not evidence that the task is unsolvable: the moving-slot
  teacher with velocity feedforward succeeds on all eleven variants.
- **BC remains weak everywhere.** Local BC is 0.00 on all variants; DAgger
  improves mean to 0.4091 (H9 passes) but still fails H5–H8.
- **Do not retune.** Report the negative/mixed robustness grid; future work
  needs new pre-registration for geometry/velocity coverage training or
  velocity-aware observations/feedforward.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report the mixed/negative robustness grid; do not tune variants, gates,
   model/DAgger budgets, or formal seeds on test.
2. Future pre-registration for moving-formation velocity/geometry coverage
   training, target-velocity-aware observations/feedforward, or explicit
   geometry/velocity curriculum (new experiment only).
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- ADR: [`../../decisions/0117-drone-moving-formation-robustness.md`](../../decisions/0117-drone-moving-formation-robustness.md)
- RFCs: [`../../rfcs/0048-drone-moving-targets.md`](../../rfcs/0048-drone-moving-targets.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- Raw results: `results/drone-moving-formation-robustness/` (ignored)
