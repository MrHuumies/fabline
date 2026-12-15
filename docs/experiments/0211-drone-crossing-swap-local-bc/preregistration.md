# Experiment 0211 — Factored local-observation separation policy

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / factored local-observation BC/DAgger separation policy
- **Task:** `world.drone.crossing-swap.v1` (local-observation view)
- **Code:** `src/fabline/harness/drone_crossing_swap_local_bc.py`
- **CLI:** `python -m fabline drone-crossing-swap-local-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085–0089, experiments 0207–0210

## Question

Can a shared factored per-drone policy learn crossing-swap separation from a
local observation (own state, own target-relative vector, and a masked
other-drone relative vector visible within 60 units) using BC/DAgger from the
separation-aware teacher? How does local BC compare with centralized BC and
does local DAgger match the teacher?

## Pilot (disclosed)

Eval seeds 110150–110169; task-layer separation_min=8.0; teacher
separation-aware PD (task success 1.00, violations 0.00, min sep 9.94, score
10.45, steps 291.3). Local observation (11 features per drone): own x, y, vx,
vy, battery, alive; own target relative dx/dy; other relative dx/dy masked to
0 when other distance >60; visibility flag. Shared per-drone MLPRegressor(64,
64, max_iter=300, random_state=0); 20 teacher episodes (11,704 rows = 2
drones × timesteps); DAgger 2 × 20 episodes.

| Policy | Task success | Violations | Min min sep | Steps | Score |
|---|---:|---:|---:|---:|---:|
| teacher | 1.00 | 0.00 | 9.94 | 291.3 | 10.45 |
| local BC | 0.65 | 0.35 | 1.50 | 733.5 | 6.83 |
| local DAgger round 1 | 0.95 | 0.00 | 9.82 | 357.4 | 9.95 |
| local DAgger round 2 | 0.90 | 0.00 | 9.77 | 419.1 | 9.45 |

Pilot rows: teacher 11,704; DAgger round 1 60,138; round 2 74,506; ~42 s.
Local BC is far stronger than centralized BC (0208: 0.10 / 0.55 violations),
and local DAgger round 1 reaches 0.95; round 2 is 0.90 (small regression but
still positive).

## Method

- Task contract: `world.drone.crossing-swap.v1` per RFC 0049;
  separation_min=8.0; task success = world success and no violation.
- Local observation per drone (11 features): own x/width, y/height, vx/thrust,
  vy/thrust, battery/battery_capacity, alive; target relative dx/scale,
  dy/scale; other relative dx/scale, dy/scale; other visible flag (`distance <=
  sensor_range=60`; relative vector zeroed when not visible). `scale =
  hypot(width, height)`.
- Shared factored policy: one `MLPRegressor(64, 64, max_iter=300,
  random_state=0)` applied independently to each drone's 11 features; output
  2D action clipped to `[-1, 1]`.
- Training: 20 teacher episodes seeds 31000–31019; DAgger 2 rounds × 20
  episodes seeds 32000–32019 / 33000–33019, student rollouts with teacher
  labels; 2 rows per timestep (one per drone).
- Baselines evaluated on 20 seeds: independent PD, teacher, hover, random,
  local BC, final local DAgger.
- Replay: final local DAgger seed 110150; deterministic state hash.
- No change to canonical world/task/contracts; no canonical collision physics.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | task success ≥0.80 and violations ≤0.05 |
| H2 independent fails | task success ≤0.20 and violations ≥0.80 |
| H3 local BC success | ≥0.50 |
| H4 local DAgger success | ≥0.80 |
| H5 local DAgger violations | ≤0.05 |
| H6 local DAgger min separation | ≥8.0 |
| H7 local DAgger near teacher score | ≥0.85 × teacher score |
| H8 local DAgger over BC | success ≥ BC +0.20 |
| H9 hover/random fail | both task success ≤0.20 |
| H10 replay/hash | exact |
| H11 cost | rows/seconds/episodes reported |

## Freeze rule

- All gates pass: positive factored local-observation baseline; no benchmark
  freeze.
- H1/H2 fail: task/baseline invalid; stop.
- H3–H8 fail: local observation/factorization result differs; report honestly
  without tuning on test.
- H9–H11 fail: baseline/reporting/determinism issue; fix before interpreting.
- Do not tune sensor_range, observation features, separation_min, teacher
  gains, model/DAgger budgets, seeds, or task on test.

## Do not

- Add canonical collision physics, new task variants, or benchmark freeze.
- Tune on eval seeds.
- Mix drone and factory scores.
