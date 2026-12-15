# Experiment 0212 — Geometry-shift robustness of the factored local policy

- **Status:** complete (positive factored local policy geometry generalization;
  all gates pass; no benchmark freeze)
- **Date:** 2026-12-16
- **Type:** world #2 / factored local-observation policy geometry robustness
- **Task:** `world.drone.crossing-swap.v1` (local-observation view)
- **Code:** `src/fabline/harness/drone_crossing_swap_local_robustness.py`
- **CLI:** `python -m fabline drone-crossing-swap-local-robustness`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085–0090, experiments 0207–0211

## Result in one paragraph

**The factored local-observation separation policy generalizes across all six
geometry variants without geometry-coverage training.** Trained only on default
geometry (20 teacher + 2 × 20 DAgger episodes; 11 features per drone, other
masked outside sensor range 60), local DAgger reaches **0.90 default, 0.95
narrow_lane, 0.90 edge_lane_low, 0.85 edge_lane_high, 1.00 wide_x, 1.00
far_start** — all **0 violations**, min separation 8.72–10.19. The centralized
default-trained control stays at 0.55/0.40 on boundary lanes; local BC is weak
(mean 0.325). Teacher is 1.00 on all variants. All ten gates pass; replay
exact; no benchmark freeze.

## Method

- Task contract: `world.drone.crossing-swap.v1` per RFC 0049;
  separation_min=8.0; task success = world success and no violation.
- Local policy: 11-feature per-drone local observation (own state, target
  relative, other relative masked outside sensor range 60 + visibility flag);
  shared `MLPRegressor(64, 64, max_iter=300, random_state=0)`; 2D action
  clipped; 2 rows/timestep.
- Centralized control: 0208/0209 protocol on default geometry (20 teacher +
  2 × 20 DAgger episodes; global 20-feature `world.observe()` → 4D action).
- Both policies trained on default geometry only with seeds 31000 / 32000 /
  33000 blocks; local rows 11,704 → 74,506; central rows 5,852 → 52,821.
- Six geometry variants from 0209/0210; fresh eval seeds 130150–130169.
- Evaluate independent PD, teacher, central DAgger, local BC, local DAgger per
  variant.
- Replay: final local DAgger on default variant seed 130150.

## Formal results

Independent PD everywhere: task success 0.00, world success 1.00, violations
1.00. Teacher everywhere: task success 1.00, violations 0.00.

| Variant | Central DAgger | Local BC | Local DAgger | Local violations | Local min sep | Local steps |
|---|---:|---:|---:|---:|---:|---:|
| default | 0.90 | 0.60 | **0.90** | 0.00 | 10.11 | 417.1 |
| narrow_lane | 0.90 | 0.75 | **0.95** | 0.00 | 10.19 | 358.2 |
| edge_lane_low | 0.55 | 0.00 | **0.90** | 0.00 | 10.09 | 413.5 |
| edge_lane_high | 0.40 | 0.15 | **0.85** | 0.00 | 10.12 | 479.6 |
| wide_x | 0.90 | 0.25 | **1.00** | 0.00 | 9.10 | 310.4 |
| far_start | 0.90 | 0.20 | **1.00** | 0.00 | 8.72 | 324.8 |

Rows: central 5,852/52,821; local 11,704/74,506; 6 variants × 20 seeds;
177.3 s. Replay: default variant, seed 130150, 299 actions, hash
`e8782e9d23f9d497f0e99275f1f9c4b914585ed23eb61c3b8372cdb90c844e23`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every variant ≥0.80, violations ≤0.05 | **pass**, 1.00 / 0.00 |
| H2 independent fails all | every variant success ≤0.20, violations ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 local BC weak | mean local BC success ≤0.50 | **pass**, 0.325 |
| H4 local interior generalizes | default/narrow/wide/far ≥0.80, violations ≤0.05 | **pass**, 0.90–1.00 |
| H5 local boundary generalizes | edge_lane_low/high ≥0.80, violations ≤0.05 | **pass**, 0.90 / 0.85 |
| H6 local over central on edges | mean edge local ≥ central +0.30 | **pass**, 0.875 vs 0.475 (+0.40) |
| H7 local DAgger over BC | mean local DAgger ≥ BC +0.40 | **pass**, 0.933 vs 0.325 |
| H8 local safety preserved | all variants violations ≤0.05, min sep ≥8 | **pass**, 0.00 / 8.72 |
| H9 replay/hash | exact | **pass** |
| H10 cost | rows/seconds/episodes/variants reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Local relative observation generalizes without coverage training.** Edge
  lanes are 0.90/0.85 vs centralized default-trained 0.55/0.40 — a +0.40 mean
  edge gain — while interior stays 0.90–1.00.
- **DAgger is still necessary for the local policy.** Local BC mean is 0.325
  (edge lanes 0.00/0.15) with many violations; DAgger raises mean to 0.933.
- **Local policy matches teacher-level performance on wide/far shifts.**
  Wide_x/far_start are 1.00 success with min separation 9.10/8.72 and
  teacher-level scores.
- **No coverage curriculum was used here.** The local policy sees the same
  20 + 2 × 20 default-geometry episodes as the centralized control; the gain
  comes from factored local relative observation.
- **One geometry set, sensor range 60, separation threshold 8.** Centralized
  control uses global observations; local sensor-range sweeps and corridor
  variants remain open; no canonical collision physics and no benchmark freeze.

## Next

1. Local-policy sensor-range sweep or separation-threshold sweep.
2. Corridor/formation variant.
3. Canonical collision physics only with a separate RFC/ADR.
4. Do not tune variants, sensor_range, observation features, separation_min,
   teacher gains, model/DAgger budgets, eval seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-crossing-swap.md`](../../tasks/drone-crossing-swap.md)
- Raw results: `results/drone-crossing-swap-local-robustness/` (ignored)
