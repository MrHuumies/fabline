# Experiment 0209 — Geometry-shift robustness of the learned separation policy

- **Status:** complete (positive robustness-boundary diagnostic: interior shifts
  generalize, edge lanes degrade completion while preserving safety; all gates
  pass; no benchmark freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / learned separation policy geometry-shift robustness
- **Task:** `world.drone.crossing-swap.v1`
- **Code:** `src/fabline/harness/drone_crossing_swap_robustness.py`
- **CLI:** `python -m fabline drone-crossing-swap-robustness`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085, ADR 0086, ADR 0087,
  experiments 0207–0208

## Result in one paragraph

**The learned separation policy generalizes to interior geometry shifts but
degrades near boundary lanes while keeping separation safe.** A fresh 0208-style
DAgger policy reaches **0.90 task success / 0 violations** on default,
narrow-lane, wide-crossing, and far-start variants, but drops to **0.55**
(edge-low) and **0.40** (edge-high) success on boundary lanes — still with
**0 violations** and min separation ≥9.15. The scripted teacher is 1.00 on all
six variants; independent PD is 0.00 success / 1.00 violations on all; BC is
weak everywhere (0.00–0.30). All nine gates pass; replay exact; no benchmark
freeze.

## Method

- Task contract: `world.drone.crossing-swap.v1` per RFC 0049; task-layer
  separation_min=8.0; task success = world success and no violation.
- Fresh policy trained exactly as 0208 on default geometry: centralized
  `world.observe()` 20 features → 4D action; `StandardScaler` +
  `MLPRegressor(hidden=(64, 64), max_iter=300, random_state=0)`; 20 teacher
  episodes seeds 31000–31019 (5,852 rows); 2 DAgger rounds × 20 episodes
  seeds 32000–32019 / 33000–33019 (52,821 rows final).
- Six geometry variants (lane y, left x, right x):
  - `default`: (20,80), (10,25), (75,90);
  - `narrow_lane`: (42,58), same x;
  - `edge_lane_low`: (8,22), same x;
  - `edge_lane_high`: (78,92), same x;
  - `wide_x`: (20,80), (5,20), (80,95);
  - `far_start`: (20,80), (5,12), (88,95).
- Evaluation: fresh seeds 130150–130169; independent PD, separation-aware
  teacher, BC, and final DAgger per variant.
- Replay: final DAgger on default variant seed 130150.

## Formal results

Independent PD on every variant: task success 0.00, world success 1.00,
violations 1.00, min separation 0.00–0.06. Teacher on every variant: task
success 1.00, violations 0.00.

| Variant | Teacher min sep | BC task | Dagger task | Dagger viol | Dagger min sep | Dagger steps |
|---|---:|---:|---:|---:|---:|---:|
| default | 10.26 | 0.05 | **0.90** | 0.00 | 10.03 | 434.7 |
| narrow_lane | 10.26 | 0.30 | **0.90** | 0.00 | 10.22 | 429.4 |
| edge_lane_low | 10.26 | 0.00 | **0.55** | 0.00 | 10.28 | 854.1 |
| edge_lane_high | 10.26 | 0.10 | **0.40** | 0.00 | 9.15 | 1038.7 |
| wide_x | 9.40 | 0.05 | **0.90** | 0.00 | 8.64 | 445.1 |
| far_start | 9.07 | 0.10 | **0.90** | 0.00 | 8.28 | 448.6 |

Rows: 5,852 teacher / 52,821 final DAgger; 6 variants × 20 seeds; 104.0 s.
Replay: default variant, seed 130150, 1,500 actions (timeout episode), hash
`1c5b23517f9ec25b9001cf7bde20d676909e6a94fb1f644633d861c8e853de0d`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every variant ≥0.80, violations ≤0.05 | **pass**, 1.00 / 0.00 |
| H2 independent fails all | every variant success ≤0.20, violations ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 default learned | success ≥0.80, violations ≤0.05, min sep ≥8 | **pass**, 0.90 / 0.00 / 10.03 |
| H4 moderate shifts generalize | narrow/wide/far ≥0.80, violations ≤0.05 | **pass**, 0.90 / 0.00 |
| H5 edge shifts degrade | low/high ≤0.70, violations ≤0.05 | **pass**, 0.55 / 0.40 |
| H6 safety preserved | all variants violations ≤0.05, min sep ≥8 | **pass**, 0.00 / 8.28 |
| H7 DAgger over BC | mean success ≥ mean BC +0.40 | **pass**, 0.758 vs 0.100 |
| H8 replay/hash | exact | **pass** |
| H9 cost | rows/seconds/episodes/variants reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Interior shifts generalize.** Narrowing the lane or moving starts farther
  does not hurt the DAgger policy (0.90 success, 0 violations).
- **Boundary lanes expose a completion weakness.** At lane y 8–22 or 78–92,
  task success falls to 0.55/0.40 with much longer episodes (854/1039 steps);
  separation safety is still preserved (0 violations, min sep 9.15–10.28).
- **The teacher is robust across all six variants.** Scripted separation-aware
  PD reaches 1.00 everywhere; the learned gap is a policy-generalization gap,
  not a task failure.
- **BC remains weak everywhere** (0.00–0.30 task success, 0.45–0.55
  violations); DAgger is still required.
- **Safety margin is smallest on longer crossings.** Far-start min sep 8.28
  and wide-x 8.64 vs separation_min 8.0; edge lanes are slower, not unsafe.
- **Centralized global-view policy only; task-layer separation only.** No
  canonical collision physics, no benchmark freeze.

## Next

1. Geometry-coverage recovery is 0210: coverage DAgger reaches 1.00 / 0
   violations on all six variants while control stays 0.55/0.40 on edge lanes.
2. Factored/local-observation separation policy is 0211; a
   separation-threshold/corridor/formation variant remains open.
3. Canonical collision physics only with a separate RFC/ADR.
4. Do not tune geometry ranges, separation_min, teacher gains, observation
   features, model/DAgger budgets, eval seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-crossing-swap.md`](../../tasks/drone-crossing-swap.md)
- Raw results: `results/drone-crossing-swap-robustness/` (ignored)
