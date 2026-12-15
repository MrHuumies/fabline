# Experiment 0212 — Geometry-shift robustness of the factored local policy

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / factored local-observation policy geometry robustness
- **Task:** `world.drone.crossing-swap.v1` (local-observation view)
- **Code:** `src/fabline/harness/drone_crossing_swap_local_robustness.py`
- **CLI:** `python -m fabline drone-crossing-swap-local-robustness`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085–0090, experiments 0207–0211

## Question

Does the factored local-observation separation policy trained in 0211 on the
default geometry generalize across the same six geometry shifts that exposed
the centralized policy's boundary-lane weakness (0209)? Can a local policy
handle boundary lanes without geometry-coverage training?

## Pilot (disclosed)

Fresh eval seeds 130150–130169; six variants from 0209/0210 (`default`,
`narrow_lane`, `edge_lane_low`, `edge_lane_high`, `wide_x`, `far_start`);
`separation_min=8.0`; sensor range 60; same 20 teacher + 2 × 20 DAgger episodes
trained on default geometry (local rows 11,704 → 74,506; centralized control
rows 5,852 → 52,821). Teacher is 1.00 / 0.00 violations on every variant;
independent PD is 0.00 / 1.00 violations.

| Variant | Central DAgger task | Local BC task | Local DAgger task | Local viol | Local min sep | Local steps |
|---|---:|---:|---:|---:|---:|---:|
| default | 0.90 | 0.60 | **0.90** | 0.00 | 10.11 | 417.1 |
| narrow_lane | 0.90 | 0.75 | **0.95** | 0.00 | 10.19 | 358.2 |
| edge_lane_low | 0.55 | 0.00 | **0.90** | 0.00 | 10.09 | 413.5 |
| edge_lane_high | 0.40 | 0.15 | **0.85** | 0.00 | 10.12 | 479.6 |
| wide_x | 0.90 | 0.25 | **1.00** | 0.00 | 9.10 | 310.4 |
| far_start | 0.90 | 0.20 | **1.00** | 0.00 | 8.72 | 324.8 |

Pilot shows local DAgger generalizes to boundary lanes (0.85–0.90) without
coverage training, while local BC remains weak (0.00–0.75, mean 0.325).

## Method

- Task contract `world.drone.crossing-swap.v1`; task-layer separation_min=8.0;
  task success = world success and no violation.
- Local policy from 0211: 11 features per drone (own state, target relative,
  other relative masked outside sensor range 60 + visibility flag); shared
  per-drone `MLPRegressor(64, 64, max_iter=300, random_state=0)`; output 2D
  action clipped.
- Centralized control retrained in this run with 0208/0209 protocol on default
  geometry (20 teacher + 2 × 20 DAgger episodes seeds 31000 / 32000 / 33000).
- Local BC/DAgger trained on default geometry with the same episode/seed
  protocol (20 teacher + 2 × 20 DAgger episodes); 2 rows per timestep.
- Evaluate independent, teacher, central DAgger, local BC, local DAgger on all
  six variants × 20 fresh eval seeds.
- Replay: final local DAgger on default variant seed 130150; exact state hash.
- No change to canonical world/task/contracts; no canonical collision physics.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every variant teacher success ≥0.80, violations ≤0.05 |
| H2 independent fails all | every variant independent success ≤0.20, violations ≥0.80 |
| H3 local BC weak | mean local BC task success across variants ≤0.50 |
| H4 local interior generalizes | default/narrow/wide/far local DAgger ≥0.80, violations ≤0.05 |
| H5 local boundary generalizes | edge_lane_low/high local DAgger ≥0.80, violations ≤0.05 |
| H6 local over central on edges | mean edge local DAgger ≥ mean edge central DAgger +0.30 |
| H7 local DAgger over BC | mean local DAgger ≥ mean local BC +0.40 |
| H8 local safety preserved | every variant local DAgger violations ≤0.05, min sep ≥8 |
| H9 replay/hash | exact |
| H10 cost | rows/seconds/episodes/variants reported |

## Freeze rule

- All gates pass: positive local-policy geometry generalization; no benchmark
  freeze.
- H1/H2 fail: task/baseline invalid; stop.
- H3–H7 fail: robustness claim differs; report honestly without test tuning.
- H8 fail: safety regression; report negative/mixed.
- H9/H10 fail: determinism/reporting issue; fix before interpreting.
- Do not tune variants, sensor_range, observation features, separation_min,
  teacher gains, model/DAgger budgets, eval seeds, or task on test.

## Do not

- Add canonical collision physics, new task variants, or benchmark freeze.
- Tune on eval seeds.
- Mix drone and factory scores.
