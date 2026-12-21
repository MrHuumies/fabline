# Experiment 0238 — Moving-formation wind robustness and wind-augmented DAgger

- **Status:** complete (**mixed**: wind-augmented DAgger is 1.00 task/world
  success / 0 collisions / 0 violations on all nine wind variants including
  held-out y/diagonal winds, but H3 default control works fails at 0.90/0.10
  collisions and H9 narrowly misses its +0.30 improvement threshold; 10 of 12
  gates pass; no retuning; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-21
- **Type:** world #2 / moving-formation wind-disturbance robustness + wind-augmented DAgger
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_wind.py`
- **CLI:** `python -m fabline drone-moving-formation-wind`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0115–0122,
  experiments 0177–0179, 0225, 0231–0237

## Result in one paragraph

**Wind-augmented DAgger is perfect across all trained and held-out wind
variants, but the formal result is mixed because the clean default control
fails its safety gate and the nonzero-wind improvement gate misses by 0.025.**
On fresh seeds 630150–630169, wind-augmented DAgger trained on x-axis winds
`{(0,0),(±0.2,0),(±0.4,0)}` reaches **1.00 task/world success / 0 collisions /
0 formation and corridor violations** on all nine variants: all five training
winds and all four held-out winds `(0,0.2)`, `(0,-0.2)`, `(0.2,0.2)`,
`(-0.2,-0.2)`, with min separation ≥8.53 and peak formation radius ≤10.54.
Mean wind DAgger success is **1.0000** vs clean control **0.7444** (nonzero
wind **1.0000** vs **0.7250**) and wind BC **0.0222**. However, **H9 wind
improves nonzero** requires `wind_nonzero ≥ control_nonzero + 0.30`, i.e.
`1.0000 ≥ 1.0250`, and misses by 0.025 because clean control still succeeds on
80% of x-axis/low-y cases and on `y_pos`/`diag_pos`. **H3 default control
works** also fails because the clean control is 0.90 task/world on default with
0.10 collisions (threshold ≤0.05). H1, H2, H4–H8, H10–H12 pass; 10 of 12
gates pass; `positive = false`; no retuning; replay exact; frozen `drone-v0.1`
untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `620150–620169`; formal seeds `630150–630169` were not
inspected before pre-registration. Wind uses existing canonical
`DroneConfig.wind` (no new mechanic/canonical state). Nine variants:
- training winds: `default` (0,0), `x_pos_low` (0.2,0), `x_neg_low` (-0.2,0),
  `x_pos_high` (0.4,0), `x_neg_high` (-0.4,0);
- held-out winds: `y_pos` (0,0.2), `y_neg` (0,-0.2), `diag_pos` (0.2,0.2),
  `diag_neg` (-0.2,-0.2).

Task `world.drone.moving-formation.v1` default geometry/velocity/constraints
unchanged from 0231/0232. Clean control: 20 teacher + 2 × 20 DAgger episodes
seeds 31000/32000/33000 at wind 0 (rows 30,000 → 176,500). Wind-augmented:
50 teacher + 2 × 50 DAgger episodes cycling five training winds (10 per
wind/round; rows 107,576 → 515,296), same 17-feature local view, sensor range
60, shared 64×64 MLP max_iter 300. Pilot 775.8 s.

| Variant | Wind | Split | Teacher | Control | Wind BC | Wind DAgger | Coll | Viol | Min sep | Peak rad |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0,0) | train | 1.00 | 0.90 | 0.00 | **1.00** | 0.00 | 0.00 | 9.94 | 10.02 |
| x_pos_low | (0.2,0) | train | 1.00 | 0.85 | 0.05 | **1.00** | 0.00 | 0.00 | 9.87 | 10.00 |
| x_neg_low | (-0.2,0) | train | 1.00 | 0.85 | 0.00 | **1.00** | 0.00 | 0.00 | 9.97 | 10.04 |
| x_pos_high | (0.4,0) | train | 1.00 | 0.95 | 0.05 | 0.90 | 0.10 | 0.00 | 0.95 | 9.91 |
| x_neg_high | (-0.4,0) | train | 1.00 | 0.75 | 0.00 | **1.00** | 0.00 | 0.00 | 9.97 | 10.12 |
| y_pos | (0,0.2) | heldout | 1.00 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.82 | 10.54 |
| y_neg | (0,-0.2) | heldout | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 8.97 | 9.90 |
| diag_pos | (0.2,0.2) | heldout | 1.00 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.43 | 10.46 |
| diag_neg | (-0.2,-0.2) | heldout | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 8.81 | 9.88 |

Pilot summary: control all mean 0.70, wind all mean 0.9889, wind BC all mean
0.0111; nonzero control mean 0.6750 vs wind 0.9875 (+0.3125). Teacher 1.00 /
1.00 / 0 collisions / 0 violations / min sep 10.27 (wind min sep 8.81 at
diag_neg) on all nine; independent PD 0.00 / collisions 1.00 all. Wind BC is
weak (0.00–0.05, collisions up to 0.95, violations up to 1.00). Control
degrades on nonzero winds (`y_neg`/`diag_neg` 0.00/collisions 1.00;
`x_neg_high` 0.75/collisions 0.25; `x_pos_low` 0.85/0.15 collisions). Wind
DAgger reaches 1.00 on eight variants but `x_pos_high` is 0.90 / world 0.90 /
collisions 0.10 / min sep 0.95 / peak 9.91 / 1036.4 steps / score 9.2610.
Pilot replay wind DAgger default seed 620150: 378 actions, exact hash
`97e00320046345ffbc64b268139b925b5e4804679987953a045d423fbccecee2`.
Pilot gates H1, H2, H4, H6, H8–H12 pass; H3, H5, H7 fail. Formal design/gates
stayed unchanged and formal seeds were fresh.

## Method

- Task contract `world.drone.moving-formation.v1` unchanged from 0231/0232:
  moving targets translate at constant velocity (RFC 0048); task-layer
  formation radius ≤11.0 and corridor band ±20 every tick including reset;
  canonical collision radius 1.0; task success = world success and no
  formation/corridor violation.
- Wind uses existing canonical `DroneConfig.wind` (state hash includes wind; no
  default behavior change). Nine fixed wind variants as in pilot; five training
  winds `{0,±0.2,±0.4} x-axis`, four held-out `{0,±0.2 y, ±(0.2,0.2) diag}`.
- Control: 20 teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000 at wind
  0.
- Wind-augmented: 50 teacher + 2 × 50 DAgger episodes cycling five training
  winds (10 per wind/round), same 17-feature local view, sensor range 60,
  shared 64×64 MLP (StandardScaler, max_iter 300, random_state 0).
- Evaluate independent PD, teacher, control DAgger, wind BC, and wind DAgger on
  all nine variants over fresh seeds 630150–630169; replay wind DAgger default
  seed 630150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 630150–630169)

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

- **Teacher:** 1.00 task/world success, 0 collisions, 0 formation/corridor
  violations on all nine variants; min sep 9.905; peak formation radius 10.031;
  steps 375.0–1139.1; score 10.261–10.263.
- **Independent PD:** 0.00 task/world, collisions 1.00 on all nine variants.
- **Control DAgger:** default 0.90/0.90 with collisions 0.10 (min sep 0.96,
  peak 10.48); x_pos_low/x_neg_low 0.95 with collisions 0.05; x_pos_high 1.00;
  x_neg_high 0.90 with collisions 0.10 / formation violations 0.05 / peak
  11.03; y_pos 1.00; y_neg 0.00 / collisions 1.00 / violations 0.05 / peak
  11.13; diag_pos 1.00; diag_neg 0.00 / collisions 1.00 / violations 0.15 /
  peak 11.61. Nonzero mean 0.7250; all mean 0.7444.
- **Wind BC:** 0.00 on seven variants, 0.05 on x_pos_low and 0.15 on
  x_pos_high; collisions 0.30–1.00; violations 0.85–1.00; mean 0.0222.
- **Wind DAgger:** 1.00 task/world / 0 collisions / 0 formation and corridor
  violations at every variant; min sep 8.53–9.62; peak formation radius
  9.80–10.54; steps 377.8–960.5; score 10.2615–10.2630.
- Summary: control all mean 0.7444 vs wind all mean 1.0000 vs wind BC 0.0222;
  nonzero control 0.7250 vs wind 1.0000 (+0.275). Rows control teacher 30,000 /
  DAgger 176,500; wind teacher 107,576 / DAgger 515,296; 20 seeds × 9 variants;
  training/eval 757.6 s.
- Replay exact: wind DAgger default seed 630150, 376 actions, hash
  `546a97116ae91f37c5c38438128d8b4fb2fc2bdfb6a67037657cc04b7235d1d5`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 / 9.91 |
| H2 independent fails all | every variant task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 default control works | default control task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **fail**, 0.90 / 0.90 / 0.10 collisions / 0.00 violations |
| H4 default wind works | default wind DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 |
| H5 trained winds recovered | all five training variants wind DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | **pass**, all 1.00 / 0.00 / 0.00 |
| H6 held-out winds transfer | all four held-out variants wind DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | **pass**, all 1.00 / 0.00 / 0.00 |
| H7 collision safety | every variant wind DAgger collisions ≤0.05, min sep ≥4 | **pass**, 0.00 / ≥8.53 |
| H8 constraints preserved | every variant wind DAgger formation/corridor violations ≤0.05 | **pass**, 0.00 / 0.00 |
| H9 wind improves nonzero | mean wind over 8 nonzero variants ≥ mean control +0.30 | **fail**, 1.0000 vs 0.7250 (+0.275 < 0.30) |
| H10 wind over BC | mean wind over all 9 variants ≥ mean wind BC +0.40 | **pass**, 1.0000 vs 0.0222 (+0.978) |
| H11 replay/hash | exact | **pass** |
| H12 cost | rows/seeds/variants/seconds reported | **pass** |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Wind-augmented DAgger fully recovers trained winds and transfers to
  held-out wind directions.** All five x-axis training winds and all four
  held-out y/diagonal winds reach 1.00 task/world with zero collisions and zero
  formation/corridor violations; min separation ≥8.53 and peak formation
  radius ≤10.54.
- **Clean control degrades under wind and is also imperfect at default on the
  formal block.** Control is 0.90 on default with 0.10 collisions, 0.75–0.95 on
  x-axis winds (collisions up to 0.25), 1.00 on y_pos/diag_pos, and 0.00 with
  1.00 collisions on y_neg/diag_neg. This causes H3 to fail and limits the
  nonzero-wind mean to 0.7250.
- **H9 misses by 0.025.** The pre-registered +0.30 improvement threshold
  requires 1.025 when control already averages 0.725 at nonzero winds; wind
  DAgger's 1.000 is a large absolute gain (+0.275) but does not clear the
  pre-registered threshold. Report mixed without lowering the gate.
- **Wind BC is not a viable baseline.** Wind BC mean 0.0222 (0.05/0.15 at two
  winds, 0.00 elsewhere) with collisions 0.30–1.00 and violations 0.85–1.00;
  H10 confirms DAgger's +0.978 advantage.
- **Pilot vs formal.** Pilot wind DAgger had one weak trained wind
  (`x_pos_high` 0.90/0.10 collisions, failing H5/H7) and H9 passed at +0.3125;
  formal wind DAgger is perfect on all nine (H5/H7 pass) but H9 misses at
  +0.275 and H3 control default fails. Do not retune; report both patterns.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report mixed wind result: wind-augmented DAgger 1.00 on all nine variants
   but H3/H9 formal gate failures; do not retune 0238 or 0231–0237.
2. Velocity-aware observations/feedforward, noise-history/recurrent filtering,
   or broader wind/noise curricula remain new pre-registrations.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- RFCs: [`../../rfcs/0048-drone-moving-targets.md`](../../rfcs/0048-drone-moving-targets.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- ADR: [`../../decisions/0122-drone-moving-formation-wind.md`](../../decisions/0122-drone-moving-formation-wind.md)
- Raw results: `results/drone-moving-formation-wind/` (ignored)
