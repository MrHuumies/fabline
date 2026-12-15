# Experiment 0211 — Factored local-observation separation policy

- **Status:** complete (positive factored local-observation BC/DAgger baseline;
  all gates pass; no benchmark freeze)
- **Date:** 2026-12-16
- **Type:** world #2 / factored local-observation BC/DAgger separation policy
- **Task:** `world.drone.crossing-swap.v1` (local-observation view)
- **Code:** `src/fabline/harness/drone_crossing_swap_local_bc.py`
- **CLI:** `python -m fabline drone-crossing-swap-local-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085–0089, experiments 0207–0210

## Result in one paragraph

**A shared factored per-drone policy with local observations learns
separation-aware crossing.** Its local observation is 11 features: own state,
own target-relative vector, and a masked other-drone relative vector visible
within 60 units. Local BC reaches **0.65 task success** (0.35 violations, min
sep 1.50, score 6.83), far stronger than centralized BC in 0208 (0.10 / 0.55).
Two DAgger rounds reach **0.95** success at round 1 and **0.90** final
(0.00 violations, min sep 9.77, score 9.4460, 419.1 steps) vs teacher 1.00 /
0.00 / 9.94 / 10.4491 / 291.3. All eleven gates pass; replay exact; no
benchmark freeze.

## Method

- Task contract: `world.drone.crossing-swap.v1` per RFC 0049; task-layer
  separation_min=8.0; task success = world success and no violation.
- Local observation per drone (11 features): own x/width, y/height, vx/thrust,
  vy/thrust, battery/battery_capacity, alive; target relative dx/scale,
  dy/scale; other relative dx/scale, dy/scale; other visible flag (`distance <=
  sensor_range=60`; relative vector zeroed when not visible); `scale =
  hypot(width, height)`.
- Shared factored policy: one `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)` applied independently to each drone; 2D action clipped to
  `[-1, 1]`; 2 training rows per timestep (one per drone).
- Training: 20 teacher episodes seeds 31000–31019 (11,704 rows); DAgger 2
  rounds × 20 episodes seeds 32000–32019 / 33000–33019 (60,138 and 74,506 rows
  final); student rollouts with teacher labels.
- Evaluation: seeds 110150–110169; independent PD, teacher, hover, random,
  local BC, final local DAgger.
- Replay: final local DAgger seed 110150.

## Formal results

| Policy | Score | Task success | World success | Violations | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|
| independent | 10.4492 | 0.00 | 1.00 | 1.00 | 0.01 | 239.2 |
| teacher | 10.4491 | 1.00 | 1.00 | 0.00 | 9.94 | 291.3 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 54.75 | 1500.0 |
| random | -0.0221 | 0.00 | 0.00 | 0.00 | 19.82 | 1500.0 |
| local BC | 6.8306 | 0.65 | 0.65 | 0.35 | 1.50 | 733.5 |
| **local DAgger** | **9.4460** | **0.90** | **0.90** | **0.00** | **9.77** | **419.1** |

### DAgger rounds

| Round | Rows | Task success | Violations | Min min sep |
|---:|---:|---:|---:|---:|
| 1 | 60,138 | 0.95 | 0.00 | 9.82 |
| 2 | 74,506 | 0.90 | 0.00 | 9.77 |

Rows: 11,704 teacher / 74,506 final DAgger; 50.8 s. Replay: seed 110150,
final local DAgger, 1,500 actions (timeout episode), hash
`616c193c25a63b85f25f56ebac090cc2435d02ec4094765291c5d5a590bc4a78`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | ≥0.80 and violations ≤0.05 | **pass**, 1.00 / 0.00 |
| H2 independent fails | ≤0.20 and violations ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 local BC success | ≥0.50 | **pass**, 0.65 |
| H4 local DAgger success | ≥0.80 | **pass**, 0.90 |
| H5 local DAgger violations | ≤0.05 | **pass**, 0.00 |
| H6 local DAgger min separation | ≥8.0 | **pass**, 9.77 |
| H7 local DAgger near teacher score | ≥0.85 × teacher | **pass**, 9.4460 vs 10.4491 |
| H8 local DAgger over BC | ≥ BC +0.20 | **pass**, +0.25 |
| H9 hover/random fail | both ≤0.20 | **pass**, 0.00 / 0.00 |
| H10 replay/hash | exact | **pass** |
| H11 cost | rows/seconds/episodes reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Local factored observation is sufficient at sensor range 60.** This equals
  the teacher's avoid radius and includes own state, target direction, and the
  other drone when close; local BC is 0.65 success vs centralized BC 0.10 in
  0208 (same eval seeds/teacher protocol).
- **DAgger closes the remaining gap.** Local DAgger round 1 reaches 0.95
  success / 0 violations / min sep 9.82; round 2 settles at 0.90 / 0 / 9.77
  with 419 steps and score 9.4460.
- **Small round-2 regression.** Round 2 is 0.05 lower than round 1; no test
  tuning; final policy is 0.10 below teacher success and ~0.58 score/128 steps
  behind teacher.
- **Shared per-drone parameters, no identity/role feature.** The same model
  acts for both drones; no centralized joint action head.
- **One geometry, one threshold, one sensor range.** Geometry robustness of the
  local policy and other sensor ranges are untested; no canonical collision
  physics and no benchmark freeze.

## Next

1. Local-policy geometry robustness or geometry-coverage local training.
2. Separation-threshold sweep or corridor/formation variant.
3. Canonical collision physics only with a separate RFC/ADR.
4. Do not tune sensor_range, observation features, separation_min, teacher
   gains, model/DAgger budgets, seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-crossing-swap.md`](../../tasks/drone-crossing-swap.md)
- Raw results: `results/drone-crossing-swap-local-bc/` (ignored)
