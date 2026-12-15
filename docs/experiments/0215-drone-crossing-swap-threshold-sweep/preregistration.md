# Experiment 0215 — Separation-threshold safety-margin sweep

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / separation-threshold margin diagnostic
- **Task:** `world.drone.crossing-swap.v1` (local-observation view)
- **Code:** `src/fabline/harness/drone_crossing_swap_threshold_sweep.py`
- **CLI:** `python -m fabline drone-crossing-swap-threshold-sweep`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085–0093, experiments 0207–0214

## Question

How much separation margin do the scripted teacher and learned local policy
have beyond the task-layer `separation_min=8.0`, and where do task success and
violations break? Independent PD should fail every threshold; local BC should
remain weak.

## Pilot (disclosed)

Fresh eval seeds 160150–160169; default crossing geometry; local sensor range
60; 20 teacher + 2 × 20 DAgger episodes (seeds 31000 / 32000 / 33000; 74,506
final rows). Each policy evaluated once per seed to record `min_separation`
and `world_success`; thresholds applied to cached outcomes.

Safety margins:

| Policy | World success | Mean min sep | Min min sep | Max min sep |
|---|---:|---:|---:|---:|
| independent | 1.00 | 0.23 | 0.01 | 0.42 |
| teacher | 1.00 | 11.13 | 9.80 | 13.06 |
| local BC | 0.50 | 6.52 | 1.57 | 11.90 |
| local DAgger | 0.85 | 11.07 | 9.64 | 12.82 |

Task success by threshold:

| Threshold | Independent | Teacher | Local BC | Local DAgger | Local DAgger viol |
|---:|---:|---:|---:|---:|---:|
| 2 | 0.00 | 1.00 | 0.50 | 0.85 | 0.00 |
| 4 | 0.00 | 1.00 | 0.50 | 0.85 | 0.00 |
| 6 | 0.00 | 1.00 | 0.50 | 0.85 | 0.00 |
| 8 | 0.00 | 1.00 | 0.50 | 0.85 | 0.00 |
| 10 | 0.00 | 0.85 | 0.50 | 0.65 | 0.20 |
| 12 | 0.00 | 0.20 | 0.00 | 0.00 | 0.85 |

## Method

- Task contract `world.drone.crossing-swap.v1`; default separation_min=8.0;
  task success = world success and no violation.
- Local policy from 0211 (11-feature per-drone observation, sensor range 60,
  shared MLPRegressor(64, 64, max_iter=300, random_state=0)); 20 teacher +
  2 × 20 DAgger episodes seeds 31000 / 32000 / 33000.
- Baselines: independent PD, separation-aware teacher, local BC, local DAgger.
- Thresholds `(2, 4, 6, 8, 10, 12)`; per-seed `world_success` and
  `min_separation` computed once per policy, then task success/violation
  recomputed exactly for each threshold from cached outcomes.
- Evaluate 20 fresh seeds 160150–160169; replay final local DAgger seed 160150.
- No change to canonical world/task/contracts; no canonical collision physics.

## Gates

| Gate | Threshold |
|---|---|
| H1 independent fails all | at every threshold task success ≤0.20 and violations ≥0.80 |
| H2 teacher at base 8 | task success ≥0.80, violations ≤0.05, min sep ≥8 |
| H3 local DAgger at base 8 | task success ≥0.80, violations ≤0.05, min sep ≥8 |
| H4 local DAgger over BC | base 8 task success ≥ BC +0.20 |
| H5 low thresholds preserved | thresholds <8: teacher and local DAgger task success ≥0.80 |
| H6 high threshold degrades | threshold 12: teacher and local DAgger task success ≤0.50, violations ≥0.50 |
| H7 local BC weak | base 8 local BC task success ≤0.60 |
| H8 replay/hash | exact |
| H9 cost | rows/seconds/episodes/thresholds reported |

## Freeze rule

- All gates pass: threshold safety-margin boundary mapped; no benchmark
  freeze.
- H1–H3 fail: task/baseline invalid; stop.
- H4–H7 fail: margin claim differs; report honestly without test tuning.
- H8/H9 fail: determinism/reporting issue; fix before interpreting.
- Do not tune thresholds, separation_min, sensor range, observation features,
  teacher gains, model/DAgger budgets, eval seeds, or task on test.

## Do not

- Add canonical collision physics, new task variants, or benchmark freeze.
- Tune on eval seeds.
- Mix drone and factory scores.
