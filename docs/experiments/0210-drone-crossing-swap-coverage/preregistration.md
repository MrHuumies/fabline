# Experiment 0210 — Geometry-coverage DAgger for crossing-swap separation

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / lane-coverage curriculum DAgger
- **Task:** `world.drone.crossing-swap.v1`
- **Code:** `src/fabline/harness/drone_crossing_swap_coverage.py`
- **CLI:** `python -m fabline drone-crossing-swap-coverage`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085–0088, experiments 0207–0209

## Question

Does training DAgger across lane/start-range geometry variants (including
boundary lanes) recover the boundary-lane completion weakness seen in 0209
(0.55/0.40) while preserving interior generalization and separation safety?

## Pilot (disclosed)

Fresh eval seeds 130150–130169; six geometry variants from 0209 (`default`,
`narrow_lane`, `edge_lane_low`, `edge_lane_high`, `wide_x`, `far_start`);
`separation_min=8.0`. Control policy: 0208 protocol on default geometry only
(20 teacher + 2 × 20 DAgger episodes). Coverage policy: 48 teacher + 2 × 48
DAgger episodes distributed cyclically across all six variants, same MLP
observation/action and seed blocks 31000 / 32000 / 33000.

| Variant | Control dagger task | Coverage dagger task | Coverage viol | Coverage min sep | Coverage steps | Coverage BC task |
|---|---:|---:|---:|---:|---:|---:|
| default | 0.90 | **1.00** | 0.00 | 10.16 | 307.4 | 0.20 |
| narrow_lane | 0.90 | **1.00** | 0.00 | 10.20 | 309.0 | 0.15 |
| edge_lane_low | 0.55 | **1.00** | 0.00 | 9.81 | 299.4 | 0.10 |
| edge_lane_high | 0.40 | **1.00** | 0.00 | 10.25 | 322.8 | 0.15 |
| wide_x | 0.90 | **1.00** | 0.00 | 9.19 | 306.2 | 0.35 |
| far_start | 0.90 | **1.00** | 0.00 | 8.85 | 308.7 | 0.10 |

Pilot teacher is 1.00 all variants; independent is 0.00 / 1.00 violations all
variants. Coverage DAgger rows 90,360; ~37 s training.

## Method

- Task contract `world.drone.crossing-swap.v1`; task-layer separation_min=8.0;
  task success = world success and no violation.
- Six variants fixed as in 0209; fresh eval seeds 130150–130169.
- Control policy: default geometry only; 20 teacher episodes seeds 31000–31019
  + 2 × 20 DAgger episodes seeds 32000–32019 / 33000–33019.
- Coverage policy: 48 teacher episodes + 2 × 48 DAgger episodes, cycling
  through all six geometry variants, seeds 31000 / 32000 / 33000;
  same centralized `world.observe()` 20 → 4D action MLPRegressor(64, 64,
  max_iter=300, random_state=0).
- Evaluate independent, teacher, control DAgger, coverage BC, coverage DAgger
  on every variant.
- Replay: coverage DAgger on default variant seed 130150; exact state hash.
- No change to canonical world/task; no canonical collision physics.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every variant teacher success ≥0.80 and violations ≤0.05 |
| H2 independent fails all | every variant independent success ≤0.20, violations ≥0.80 |
| H3 boundary recovered | edge_lane_low/high coverage DAgger success ≥0.80, violations ≤0.05 |
| H4 interior preserved | default/narrow/wide/far coverage DAgger success ≥0.80, violations ≤0.05 |
| H5 coverage improves edge | mean edge coverage DAgger success ≥ control +0.30 |
| H6 control boundary weak | mean edge control DAgger success ≤0.70 |
| H7 safety preserved | every variant coverage DAgger violations ≤0.05, min sep ≥8 |
| H8 coverage over BC | mean coverage DAgger success ≥ mean coverage BC +0.40 |
| H9 replay/hash | exact |
| H10 cost | rows/episodes/variants/seconds reported |

## Freeze rule

- All gates pass: geometry-coverage curriculum recovers boundary lanes; no
  benchmark freeze.
- H1–H2 fail: task/baseline invalid; stop.
- H3–H6 fail: recovery claim differs; report honestly without test tuning.
- H7 fail: safety regression; report negative/mixed.
- H8–H10 fail: baseline/reporting issue; fix before interpreting.
- Do not tune variants, separation_min, teacher gains, model budgets, episode
  budgets, observation features, eval seeds, or task on test.

## Do not

- Add canonical collision physics, new task variants, or benchmark freeze.
- Tune on eval seeds.
- Mix drone and factory scores.
