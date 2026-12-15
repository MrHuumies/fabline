# Experiment 0210 — Geometry-coverage DAgger for crossing-swap separation

- **Status:** complete (positive geometry-coverage recovery; all gates pass; no
  benchmark freeze)
- **Date:** 2026-12-16
- **Type:** world #2 / lane-coverage curriculum DAgger
- **Task:** `world.drone.crossing-swap.v1`
- **Code:** `src/fabline/harness/drone_crossing_swap_coverage.py`
- **CLI:** `python -m fabline drone-crossing-swap-coverage`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085–0088, experiments 0207–0209

## Result in one paragraph

**Training DAgger across the lane/start-range geometry variants closes the
0209 boundary-lane weakness completely.** The coverage-trained policy reaches
**1.00 task success on all six variants** (default, narrow_lane,
edge_lane_low, edge_lane_high, wide_x, far_start) with **0.00 violations**,
min separation 8.85–10.25, and scores matching the scripted teacher (10.45–10.58).
The default-trained control remains at 0.55/0.40 on boundary lanes; coverage
BC is weak everywhere (0.10–0.35, violations 0.30–0.65). All ten gates pass;
replay exact; no benchmark freeze.

## Method

- Task contract: `world.drone.crossing-swap.v1` per RFC 0049; task-layer
  separation_min=8.0; task success = world success and no violation.
- Six geometry variants fixed as in 0209; fresh eval seeds 130150–130169.
- Control policy: 0208 protocol on default geometry only — 20 teacher episodes
  seeds 31000–31019 (5,852 rows) + 2 × 20 DAgger episodes seeds 32000–32019 /
  33000–33019 (52,821 rows final).
- Coverage policy: 48 teacher episodes + 2 × 48 DAgger episodes cycling
  through all six geometry variants, seeds 31000 / 32000 / 33000; same
  centralized `world.observe()` 20 → 4D action `MLPRegressor(64, 64,
  max_iter=300, random_state=0)`; 14,254 teacher rows / 90,360 final DAgger
  rows.
- Evaluation per variant: independent PD, separation-aware teacher, control
  DAgger, coverage BC, coverage DAgger.
- Replay: coverage DAgger on default variant seed 130150.

## Formal results

Independent PD on every variant: task success 0.00, world success 1.00,
violations 1.00. Teacher on every variant: task success 1.00, violations 0.00.

| Variant | Control task | Coverage task | Coverage viol | Coverage min sep | Coverage steps | Coverage score | Coverage BC task |
|---|---:|---:|---:|---:|---:|---:|---:|
| default | 0.90 | **1.00** | 0.00 | 10.16 | 307.4 | 10.4513 | 0.20 |
| narrow_lane | 0.90 | **1.00** | 0.00 | 10.20 | 309.0 | 10.4512 | 0.15 |
| edge_lane_low | 0.55 | **1.00** | 0.00 | 9.81 | 299.4 | 10.4511 | 0.10 |
| edge_lane_high | 0.40 | **1.00** | 0.00 | 10.25 | 322.8 | 10.4510 | 0.15 |
| wide_x | 0.90 | **1.00** | 0.00 | 9.19 | 306.2 | 10.5216 | 0.35 |
| far_start | 0.90 | **1.00** | 0.00 | 8.85 | 308.7 | 10.5795 | 0.10 |

Rows: control 5,852/52,821; coverage 14,254/90,360; 6 variants × 20 seeds;
146.9 s. Replay: default variant, seed 130150, 323 actions, hash
`724d588d9ed55f8c998d4521eb2fc9b53d4fbaa42bedabfba08f90a5e023409e`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every variant ≥0.80, violations ≤0.05 | **pass**, 1.00 / 0.00 |
| H2 independent fails all | every variant success ≤0.20, violations ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 boundary recovered | edge_lane_low/high coverage ≥0.80, violations ≤0.05 | **pass**, 1.00 / 0.00 |
| H4 interior preserved | default/narrow/wide/far coverage ≥0.80, violations ≤0.05 | **pass**, 1.00 / 0.00 |
| H5 coverage improves edge | mean edge coverage ≥ control +0.30 | **pass**, 1.00 vs 0.475 (+0.525) |
| H6 control boundary weak | mean edge control ≤0.70 | **pass**, 0.475 |
| H7 safety preserved | all variants coverage violations ≤0.05, min sep ≥8 | **pass**, 0.00 / 8.85 |
| H8 coverage over BC | mean coverage ≥ mean coverage BC +0.40 | **pass**, 1.00 vs 0.175 |
| H9 replay/hash | exact | **pass** |
| H10 cost | rows/episodes/variants/seconds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Geometry coverage fixes the learned boundary weakness.** Default-only
  DAgger is 0.55/0.40 on edge lanes; coverage-trained DAgger is 1.00 on all six
  variants with 0 violations and teacher-level scores/steps.
- **Interior shifts are preserved, not traded away.** Default/narrow/wide/far
  all stay 1.00 with min separation 8.85–10.20.
- **BC remains insufficient even with coverage.** Coverage BC averages 0.175
  task success with violations 0.30–0.65; DAgger remains essential.
- **More episodes and geometry diversity are doing the work.** Control uses
  20/20 episodes on one geometry; coverage uses 48/48 episodes across six
  geometries (90,360 rows).
- **One centralized global-view policy, one set of six fixed variants, one
  separation threshold.** Not a general formation/collision controller; no
  canonical collision physics and no benchmark freeze.

## Next

1. Separation-threshold sweep or corridor/formation variant.
2. Factored/local-observation separation policies or unseen-geometry tests.
3. Canonical collision physics only with a separate RFC/ADR.
4. Do not tune variants, separation_min, teacher gains, model budgets, episode
   budgets, observation features, eval seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-crossing-swap.md`](../../tasks/drone-crossing-swap.md)
- Raw results: `results/drone-crossing-swap-coverage/` (ignored)
