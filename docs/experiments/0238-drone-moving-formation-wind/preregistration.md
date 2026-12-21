# Experiment 0238 — Moving-formation wind robustness and wind-augmented DAgger

- **Status:** preregistered
- **Date:** 2026-12-21
- **Type:** world #2 / moving-formation wind-disturbance robustness + wind-augmented DAgger
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_wind.py`
- **CLI:** `python -m fabline drone-moving-formation-wind`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0115–0121,
  experiments 0177–0179, 0225, 0231–0237

## Question

Does the clean default-trained 17-feature local moving-formation DAgger policy
degrade under canonical wind disturbances, and does wind-augmented DAgger
trained on x-axis winds recover all trained winds while transferring to held-out
orthogonal/diagonal wind directions without losing default behavior, collision
safety, or formation/corridor constraints?

## Pilot (disclosed)

Pilot eval seeds `620150–620169`; formal seeds `630150–630169` were not inspected
before this pre-registration. Wind uses existing canonical `DroneConfig.wind`
(no new mechanic/canonical state). Nine variants:
- training winds: `default` (0,0), `x_pos_low` (0.2,0), `x_neg_low` (-0.2,0),
  `x_pos_high` (0.4,0), `x_neg_high` (-0.4,0);
- held-out winds: `y_pos` (0,0.2), `y_neg` (0,-0.2), `diag_pos` (0.2,0.2),
  `diag_neg` (-0.2,-0.2).

Task `world.drone.moving-formation.v1` default geometry/velocity/constraints
unchanged from 0231/0232. Clean control: 20 teacher + 2 × 20 DAgger episodes
seeds 31000/32000/33000 at wind 0 (rows 30,000 → 176,500). Wind-augmented:
50 teacher + 2 × 50 DAgger episodes cycling the five training winds (10 per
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
diag_neg) on all nine variants; independent PD 0.00 / collisions 1.00 all.
Wind BC is weak (0.00–0.05, collisions up to 0.95, violations up to 1.00).
Control degrades on nonzero winds (`y_neg`/`diag_neg` 0.00/collisions 1.00;
`x_neg_high` 0.75/collisions 0.25; `x_pos_low` 0.85/0.15 collisions). Wind
DAgger reaches 1.00 on eight variants but `x_pos_high` is 0.90 / world 0.90 /
collisions 0.10 / min sep 0.95 / peak 9.91 / 1036.4 steps / score 9.2610.
Pilot replay wind DAgger default seed 620150: 378 actions, exact hash
`97e00320046345ffbc64b268139b925b5e4804679987953a045d423fbccecee2`.
Pilot gates H1, H2, H4, H6, H8, H9, H10, H11, H12 pass; H3 default control
works (0.90/0.10 collisions), H5 trained winds recovered (`x_pos_high`), and
H7 collision safety (`x_pos_high`) fail. Formal design/gates are unchanged and
formal seeds are fresh.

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
- Wind-augmented: 50 teacher + 2 × 50 DAgger episodes cycling the five training
  winds (10 per wind/round), same 17-feature local view, sensor range 60,
  shared 64×64 MLP (StandardScaler, max_iter 300, random_state 0).
- Evaluate independent PD, teacher, control DAgger, wind BC, and wind DAgger on
  all nine variants over fresh seeds 630150–630169; replay wind DAgger default
  seed 630150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails all | every variant task success ≤0.20, collisions ≥0.80 |
| H3 default control works | default control DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H4 default wind works | default wind DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H5 trained winds recovered | all five training variants wind DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H6 held-out winds transfer | all four held-out variants wind DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H7 collision safety | every variant wind DAgger collisions ≤0.05, min sep ≥4 |
| H8 constraints preserved | every variant wind DAgger formation/corridor violations ≤0.05 |
| H9 wind improves nonzero | mean wind DAgger over 8 nonzero variants ≥ mean control DAgger +0.30 |
| H10 wind over BC | mean wind DAgger over all 9 variants ≥ mean wind BC +0.40 |
| H11 replay/hash | exact (wind DAgger default seed 630150) |
| H12 cost | rows/seeds/variants/seconds reported |

## Freeze rule

- All gates pass: wind-augmented DAgger recovers trained winds and transfers to
  held-out wind directions with safety/constraints preserved; no benchmark
  freeze.
- H5/H6/H7/H8/H9/H10 fail: wind robustness claim differs; report honestly
  without test tuning.
- H1/H2/H3/H4 fail: task/control/reference invalid; report.
- H11/H12 fail: determinism/reporting issue; fix before interpreting.
- Do not tune wind variants, training winds, budgets, features, gates, or
  formal seeds on test; do not retune 0231–0237.

## Do not

- Change canonical defaults, collision physics, or frozen `drone-v0.1`.
- Add hidden state or new mechanics; wind stays canonical `DroneConfig.wind`.
- Freeze a benchmark or mix drone/factory scores.
