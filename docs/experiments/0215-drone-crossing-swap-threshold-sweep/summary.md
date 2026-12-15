# Experiment 0215 — Separation-threshold safety-margin sweep

- **Status:** complete (positive threshold/margin diagnostic; all gates pass;
  no benchmark freeze)
- **Date:** 2026-12-16
- **Type:** world #2 / separation-threshold margin diagnostic
- **Task:** `world.drone.crossing-swap.v1` (local-observation view)
- **Code:** `src/fabline/harness/drone_crossing_swap_threshold_sweep.py`
- **CLI:** `python -m fabline drone-crossing-swap-threshold-sweep`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085–0093, experiments 0207–0214

## Result in one paragraph

**The task-layer `separation_min=8.0` sits inside the safety margin of both the
scripted teacher and learned local DAgger, while threshold 12 breaks both.**
At threshold 8, teacher task success is **1.00** (min sep 9.80) and local
DAgger is **0.85** (0.00 violations, min sep 9.64); thresholds 2–6 preserve the
same success. At threshold 10 they drop to 0.85/0.65; at threshold 12 they drop
to 0.20/0.00 with violations 0.80/0.85. Independent PD fails every threshold
(0.00 success, 1.00 violations; min sep 0.01–0.42); local BC is 0.50 / 0.50
violations at threshold 8. All nine gates pass; replay exact; no benchmark
freeze.

## Method

- Task contract `world.drone.crossing-swap.v1`; default separation_min=8.0;
  task success = world success and no violation.
- Local policy from 0211: 11 features per drone, sensor range 60, shared
  MLPRegressor(64, 64, max_iter=300, random_state=0); 20 teacher + 2 × 20
  DAgger episodes seeds 31000 / 32000 / 33000 (11,704 → 74,506 rows).
- Baselines: independent PD, separation-aware teacher, local BC, local DAgger.
- Thresholds `(2,4,6,8,10,12)`; per-seed `world_success` and `min_separation`
  computed once per policy, then task success/violations recomputed exactly
  from cached outcomes for each threshold.
- Evaluation: fresh seeds 160150–160169; replay local DAgger seed 160150.
- No change to canonical world/task/contracts; no canonical collision physics.

## Formal results

### Safety margins by policy

| Policy | World success | Mean min sep | Min min sep | Max min sep |
|---|---:|---:|---:|---:|
| independent | 1.00 | 0.23 | 0.01 | 0.42 |
| teacher | 1.00 | 11.13 | 9.80 | 13.06 |
| local BC | 0.50 | 6.52 | 1.57 | 11.90 |
| local DAgger | 0.85 | 11.07 | 9.64 | 12.82 |

### Task success by threshold

| Threshold | Independent | Teacher | Local BC | Local DAgger | Local DAgger viol |
|---:|---:|---:|---:|---:|---:|
| 2 | 0.00 | 1.00 | 0.50 | 0.85 | 0.00 |
| 4 | 0.00 | 1.00 | 0.50 | 0.85 | 0.00 |
| 6 | 0.00 | 1.00 | 0.50 | 0.85 | 0.00 |
| 8 | 0.00 | 1.00 | 0.50 | 0.85 | 0.00 |
| 10 | 0.00 | 0.85 | 0.50 | 0.65 | 0.20 |
| 12 | 0.00 | 0.20 | 0.00 | 0.00 | 0.85 |

Rows: 11,704 teacher / 74,506 final DAgger; 20 seeds; 6 thresholds; 41.2 s.
Replay: seed 160150, local DAgger, 293 actions, hash
`f08d46b28fe2c9736c3a200eff35283e549ce2c9d0c3679a756f4a57cbae48b2`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 independent fails all | every threshold success ≤0.20, violations ≥0.80 | **pass**, 0.00 / 1.00 |
| H2 teacher at base 8 | success ≥0.80, violations ≤0.05, min sep ≥8 | **pass**, 1.00 / 0.00 / 9.80 |
| H3 local DAgger at base 8 | success ≥0.80, violations ≤0.05, min sep ≥8 | **pass**, 0.85 / 0.00 / 9.64 |
| H4 local DAgger over BC | base success ≥ BC +0.20 | **pass**, 0.85 vs 0.50 (+0.35) |
| H5 low thresholds preserved | thresholds <8 teacher/local ≥0.80 | **pass**, 1.00 / 0.85 |
| H6 high threshold degrades | threshold 12 teacher/local ≤0.50, violations ≥0.50 | **pass**, 0.20/0.00, 0.80/0.85 |
| H7 local BC weak | base BC success ≤0.60 | **pass**, 0.50 |
| H8 replay/hash | exact | **pass** |
| H9 cost | rows/seconds/episodes/thresholds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Base threshold 8 has a margin of ~1.6–1.8 units.** Teacher min min sep
  9.80 and local DAgger 9.64; both clear threshold 8 with 0 violations.
- **Threshold 10 exceeds the learned safety margin.** Teacher 0.85 (min sep
  9.80 means some episodes below 10) and local DAgger 0.65; threshold 12 breaks
  both (0.20/0.00).
- **Independent PD fails at every threshold >2** despite world success 1.00;
  its min separation never exceeds 0.42.
- **Local BC is weak and unsafe.** 0.50 task success, 0.50 violations, min sep
  1.57; DAgger is required.
- **Task-layer separation coverage is now mapped** across task audit, scripted
  and learned baselines, geometry/range shifts, local observation, and
  threshold margins. Canonical collision/formation physics remains a separate
  RFC/ADR decision.
- **No benchmark freeze.**

## Next

1. Canonical collision/formation physics only with a separate RFC/ADR.
2. Combined geometry × range augmentation or corridor/formation task variant
   under RFC 0049.
3. Do not tune thresholds, separation_min, sensor range, observation features,
   teacher gains, model/DAgger budgets, eval seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-crossing-swap.md`](../../tasks/drone-crossing-swap.md)
- Raw results: `results/drone-crossing-swap-threshold-sweep/` (ignored)
