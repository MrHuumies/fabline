# Experiment 0226 — Geometry-shift robustness of formation-convoy local policy

- **Status:** complete (**mixed**: H6 constraint-preservation fails; 9 of 10
  gates pass; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-17
- **Type:** world #2 / learned formation-convoy geometry-shift robustness
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy_robustness.py`
- **CLI:** `python -m fabline drone-formation-convoy-robustness`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0108, ADR 0109, ADR 0110,
  experiments 0222, 0224–0225

## Result in one paragraph

**The 0225 local-view formation-convoy DAgger policy transfers to lane and
formation-radius shifts with zero collisions, but fails the formation-radius
constraint under travel-span shifts.** On fresh seeds 380150–380169, local
DAgger reaches 1.00 task/world success with 0 collisions/violations on
default, `high_lane`, `small_formation`, and `large_formation`; `low_lane` is
0.90 with 0 collisions/violations. However, `wide_travel` is **0.50 task
success** (world 1.00, zero collisions, formation violations 0.50, peak
formation radius 12.53) and `far_travel` is **0.00 task success** (world 0.60,
zero collisions, formation violations 1.00, peak 16.16, final distance 2.01),
so **H6 constraints preserved fails**. Collision safety holds everywhere
(collisions 0.00, min sep ≥5.60; H5 passes). Independent PD fails all variants
(0.00 / collisions 1.00); teacher is 1.00 / 0 collisions / 0 violations on all;
local BC mean success 0.0143; local DAgger mean 0.7714. Nine of ten gates pass;
`positive = false`; result is not retuned.

## Pilot (disclosed)

Pilot eval seeds `370150–370169`; formal seeds `380150–380169` were not
inspected before pre-registration. One local DAgger policy was trained on
default geometry exactly as 0225 (20 teacher + 2 × 20 DAgger episodes seeds
31000/32000/33000, 17-feature local view, sensor range 60, shared 64×64 MLP
max_iter 300, collision radius 1; rows 37,492 → 193,788; 538.1 s incl. eval).
Variants: lengths/radii: default lane 40–60/centers 24–76/radius 7–9;
`low_lane` 20–30; `high_lane` 70–80; `wide_travel` centers 18/82;
`far_travel` 14/86; `small_formation` 4.5–6.0; `large_formation` 9.2–10.2;
all corridor half-width 20, formation-radius max 11, angles {0, π/4}.

| Variant | Teacher | Local BC | Local DAgger | Coll | Viol | Min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| default | 1.00 | 0.05 | 1.00 | 0.00 | 0.00 | 8.87 | 466.8 |
| low_lane | 1.00 | 0.00 | 0.95 | 0.00 | 0.00 | 8.31 | 510.6 |
| high_lane | 1.00 | 0.00 | 1.00 | 0.00 | 0.00 | 8.20 | 468.8 |
| wide_travel | 1.00 | 0.00 | 0.55 | 0.00 | 0.45 | 7.70 | 532.4 |
| far_travel | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 7.20 | 870.9 |
| small_formation | 1.00 | 0.00 | 1.00 | 0.00 | 0.00 | 5.30 | 463.9 |
| large_formation | 1.00 | 0.00 | 1.00 | 0.00 | 0.00 | 11.15 | 468.1 |

Pilot summary: mean BC 0.0071, mean DAgger 0.7857; independent fails all
(0.00 / collisions 1.00); teacher 1.00 / 0 collisions / 0 violations all
variants. Pilot replay local DAgger default seed 370150: 468 actions, exact.
Pilot H6 failed due travel formation violations; formal design/gates stayed
unchanged and formal seeds were fresh.

## Method

- Task contract `world.drone.formation-convoy.v1` unchanged from 0224;
  task-layer formation radius ≤11.0 and corridor band ±20 checked every tick
  including reset; canonical collision radius 1.0; task success = world success
  and no violation.
- Train one shared 17-feature local-view BC/DAgger policy on default geometry:
  20 teacher episodes seeds 31000–31019 + 2 × 20 DAgger episodes seeds
  32000–32019 / 33000–33019; shared 64×64 MLP (StandardScaler, max_iter 300,
  random_state 0), sensor range 60.
- Evaluate independent PD, teacher, local BC, local DAgger on seven fixed
  variants over fresh formal seeds `380150–380169`.
- Replay local DAgger on `default` seed 380150; exact canonical state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 380150–380169)

| Variant | Teacher | Local BC | Local DAgger | World success | Coll | Viol | Form viol | Corr viol | Min sep | Peak form rad | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | 1.00 | 0.10 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.24 | 9.13 | 467.1 |
| low_lane | 1.00 | 0.00 | **0.90** | 0.90 | 0.00 | 0.00 | 0.00 | 0.00 | 8.58 | 10.10 | 562.6 |
| high_lane | 1.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 8.61 | 9.57 | 469.8 |
| wide_travel | 1.00 | 0.00 | **0.50** | 1.00 | 0.00 | 0.50 | 0.50 | 0.00 | 7.82 | 12.53 | 524.6 |
| far_travel | 1.00 | 0.00 | **0.00** | 0.60 | 0.00 | 1.00 | 1.00 | 0.00 | 7.27 | 16.16 | 997.9 |
| small_formation | 1.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 5.60 | 6.31 | 465.9 |
| large_formation | 1.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 11.19 | 10.64 | 468.2 |

- Independent PD: 0.00 task/world success and collisions 1.00 on every variant
  (formation violations 0.60; min sep 0.30–0.39).
- Teacher: 1.00 task/world success, 0 collisions/violations every variant
  (min sep 9.54; peak formation radius 8.98–10.19; score 10.3661–10.5102).
- Local DAgger travel failures: `wide_travel` world success 1.00 but half the
  episodes exceed formation radius max 11 (peak 12.53), final distance 0.74;
  `far_travel` world success 0.60, mean final distance 2.01, peak formation
  radius 16.16, zero collisions, zero corridor violations.
- Summary: mean BC 0.0143, mean DAgger 0.7714; rows teacher 37,492 / DAgger
  193,788; training/eval 538.7 s. Replay exact: default variant seed 380150, 469
  actions, hash
  `5c5896235dfc9b479340b5e99b992ccbf877bd3e7f7e12cf5e480240f46455c6`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 0.00 / 0.00 / 0.00 / 9.54 |
| H2 independent fails all | every variant task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 local BC weak | mean local BC success ≤0.20 | **pass**, 0.0143 |
| H4 default preserved | default DAgger task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, 1.00 / 0.00 / 0.00 / 0.00 |
| H5 collision safety preserved | every variant collisions ≤0.05, min sep ≥4 | **pass**, 0.00 / 5.60 |
| H6 constraints preserved | every variant formation violations ≤0.05, corridor violations ≤0.05 | **fail**, wide_travel 0.50 / far_travel 1.00 formation violations |
| H7 non-travel generalizes | low/high lane, small/large formation success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, 0.90–1.00 / 0.00 / 0.00 |
| H8 DAgger over BC | mean DAgger ≥ mean BC +0.40 | **pass**, 0.7714 vs 0.0143 (+0.757) |
| H9 replay/hash | exact | **pass** |
| H10 cost | rows/episodes/variants/seconds reported | **pass** |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Lane and formation-radius shifts transfer.** Low/high lanes and
  small/large formations keep 0.90–1.00 success, zero collisions, zero
  formation/corridor violations, and min separation ≥5.60.
- **Travel-span shifts break the formation constraint, not collision safety.**
  `wide_travel` reaches world success 1.00 but fails task success in half the
  episodes; `far_travel` world success drops to 0.60 and task success to 0.00
  because formation radius peaks at 16.16 vs the 11.0 limit. Collision safety
  remains intact (0 collisions, min sep ≥7.27) and corridor violations are 0.
- **Default geometry remains intact.** Default local DAgger 1.00 / 0 / 0 / 0,
  min sep 9.24, score 10.3719, matching teacher behavior.
- **BC remains unsafe/weak.** Mean local BC success 0.0143, collisions
  0.45–1.00, violations 0.85–1.00; DAgger is required.
- **Be honest about scope.** Scale/translation shifts within the trained
  geometry family generalize, but travel-span extrapolation does not preserve
  formation discipline at this budget; do not retune 0226 on formal seeds.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report the mixed travel-shift robustness result; do not add travel-span
   variants to training or retune gates on formal seeds.
2. If pursuing transfer, pre-register a new training/curriculum experiment
   (e.g., travel-span coverage or geometry randomization) on fresh seeds.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-formation-convoy.md`](../../tasks/drone-formation-convoy.md)
- ADR: [`../../decisions/0110-drone-formation-convoy-robustness.md`](../../decisions/0110-drone-formation-convoy-robustness.md)
- RFCs: [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md)
- Raw results: `results/drone-formation-convoy-robustness/` (ignored)
