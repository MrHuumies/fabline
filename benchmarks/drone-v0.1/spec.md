# drone-v0.1 benchmark specification

- **Status:** **draft; not frozen; freeze blocked by H6** (owner approval and a
  new pre-registration/fresh test split required before freeze)
- **Version:** 0.1.0
- **Date:** 2026-12-16
- **World:** `drone` world #2, world version `0.1.0`
- **Plan:** `drone-control-v0.1`
- **Scope RFC:** [RFC 0051](../../docs/rfcs/0051-drone-benchmark-v0.1.md)
- **Scope ADR:** [ADR 0098](../../docs/decisions/0098-drone-benchmark-scope.md)
- **Runner:** `python -m fabline benchmark-drone-v01 --out results/drone-v0.1`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Check:** `python -m fabline benchmark-drone-v01 --out results/drone-v0.1 --check-expected benchmarks/drone-v0.1/expected/summary.json`
- **Predecessor/factory ladder:** untouched; `factory-v0.19` remains the current frozen benchmark

## Purpose

`drone-v0.1` is the first draft benchmark for the isolated 2D drone world. It
packages four existing task contracts spanning local spatial control,
partial-observability search, noisy communication/history, and canonical
multi-agent collision. It is a control/imitation suite; it is not mixed with
the frozen factory ladder.

## Tasks

| Key | Task ID | Version | Axis |
|---|---|---|---|
| gap-waypoint | `world.drone.gap-waypoint.v1` | 0.1.0 | local sensing / spatial control |
| random-search | `world.drone.random-search.v1` | 0.1.0 | partial observability / search |
| noisy-partial-report | `world.drone.noisy-partial-report.v1` | 0.1.0 | communication / noise / history |
| collision-swap | `world.drone.collision-swap.v1` | 0.1.1 | multi-agent / canonical collision |

Task geometry, success rules, seeds, and replay contracts follow their task
cards. Canonical collision radius is opt-in `1.0` for collision-swap; default
world behavior is unchanged.

## Splits and budgets

Splits are disjoint episode-seed ranges; no frame splits. The validation seeds
were reserved for budget selection, and the test seeds were not inspected
before the formal expected-summary run.

| Task | Train seed start | Train/DAgger budget | Val seeds | Test seeds |
|---|---:|---|---|---|
| gap-waypoint | 300000 | 5 teacher + 2 × 5 DAgger | 310000–310009 | 311000–311009 |
| random-search | 300000 | 20 teacher + 1 × 10 DAgger | 310000–310009 | 311000–311009 |
| noisy-partial-report | 300000 | 5 teacher + 1 × 5 DAgger | 310000–310009 | 311000–311009 |
| collision-swap | 300000 | 20 teacher + 2 × 20 DAgger | 310000–310009 | 311000–311009 |

All teacher and DAgger seeds fall inside the declared train range
`[300000, 304000)`; the runner's split manifest checks disjointness and records
the per-task seed lists plus a SHA-256 digest.

Learned baselines use `StandardScaler + MLPRegressor(hidden=(64, 64),
max_iter=300, random_state=0)` from the dev dependency set. Fixed-window GRU
baselines (0176/0189) require the optional `[train]` extra and remain documented
experiment diagnostics, not part of the dependency-free expected-summary
check.

## Baselines

- **gap-waypoint:** hover, seeded random, target-only PD, scripted local
  potential, BC, DAgger.
- **random-search:** hover, seeded random, privileged PD, scripted sweep, BC,
  DAgger.
- **noisy-partial-report:** hover, seeded random, scripted noisy band, no-report
  band, BC, DAgger.
- **collision-swap:** independent PD, scripted separation-aware PD, hover,
  seeded random, local BC, local DAgger. Evaluation uses the canonical collision
  world (`drone_collision_radius=1.0`).

## Metrics

Primary: task success rate over fixed test seeds. Secondary: mean score,
collision rate, mean steps, mean final distance, plus task-specific hidden-at-
reset, report-count, and minimum-separation diagnostics. Expected summary
tolerance: `rtol=0.03`, `atol=0.02`.

## Reference gates

| Gate | Threshold |
|---|---|
| H1 gap teacher | local potential-test success ≥0.80, collision ≤0.20 |
| H2 gap DAgger | DAgger success ≥0.90, collision ≤0.05 |
| H3 random teacher | sweep success ≥0.80, collision ≤0.20, target hidden at reset 1.0 |
| H4 random DAgger | DAgger success ≥0.90, collision ≤0.05 |
| H5 noisy band | band_noisy success ≥0.80, exactly one report, target hidden at reset 1.0 |
| H6 noisy DAgger | DAgger success ≥0.80, collision ≤0.05, exactly one report |
| H7 collision teacher | separation-aware success ≥0.80, collision ≤0.05 |
| H8 collision DAgger | local DAgger success ≥0.80, collision ≤0.05 |
| H9 replay exact | all four task replays reproduce the recorded state hash |
| H10 splits valid | split digest/seed lists valid and disjoint |

## Expected result

Draft formal test block on seeds 311000–311009 (10 seeds/task; split digest
`337d074b2b6eca4b0dbf9fbc1735e4f819c19f19d5dce0cf44f704448be72c49`).
**9 of 10 gates pass; H6 fails** (noisy-partial-report DAgger success 0.70 <
0.80, validation 1.00). No gate was lowered and no test tuning was performed;
this draft is **not freeze-ready**. Full machine-readable reference values and
replay hashes are in [`expected/summary.json`](expected/summary.json).

| Task | Method | Score | Success | Collision/violation | Steps |
|---|---|---:|---:|---:|---:|
| gap-waypoint | local_potential | 10.3628 | 1.00 | 0.00 | 418.2 |
| gap-waypoint | bc | 7.2600 | 0.70 | 0.10 | 831.3 |
| gap-waypoint | dagger | 10.3628 | 1.00 | 0.00 | 416.8 |
| random-search | sweep | 10.3657 | 1.00 | 0.00 | 462.9 |
| random-search | bc | 2.0342 | 0.20 | 0.70 | 1270.2 |
| random-search | dagger | 10.3657 | 1.00 | 0.00 | 488.0 |
| noisy-partial-report | band_noisy | 10.3617 | 1.00 | 0.00 | 1128.3 |
| noisy-partial-report | no_report | 0.3145 | 0.00 | 0.00 | 6000.0 |
| noisy-partial-report | bc | 2.1413 | 0.20 | 0.30 | 5020.1 |
| noisy-partial-report | dagger | 7.3212 | **0.70** | 0.00 | 2445.4 |
| collision-swap | separation_aware | 10.4551 | 1.00 | 0.00 | 291.6 |
| collision-swap | local_bc | 2.3044 | 0.20 | 0.00 | 1287.0 |
| collision-swap | local_dagger | 10.4557 | 1.00 | 0.00 | 299.3 |

Trivial floors (hover/random) and task-specific PD baselines are in
`expected/summary.json`; random-search target hidden at reset is 1.0 and
noisy-partial-report target hidden at reset is 1.0. Collision-swap separation
margin: teacher min span 11.10, local DAgger 11.23, independent 0.53.
Replay hashes (all exact): gap `474581e07003f18b725862cbf6ab7df0248b0f837ce589901e4ee8cfdad7a522`,
random-search `4053ba427bcd33207abbe4dc0199af1da8a4b894e47082164c378481efaede55`,
noisy-partial-report `75f9baa9cb51bcd40fa5f96941aaa26c33ba12bfab2d58fc65eb69bb7c7da31f`,
collision-swap `5361d25c5ce5aba9b01de3be0e0f318a30576e026f91553442cdeec2699aa499`.

Gates: H1–H5, H7–H10 pass; **H6 noisy DAgger fails** (0.70 < 0.80).

## Scope cuts

- **Draft, not frozen:** no tag, public leaderboard, or immutable status; test
  seeds and expected summary are draft reference evidence pending owner approval.
- **Validation metrics are not in expected summary:** validation seeds are
  reserved for budget selection/disjointness; expected summary reports the fixed
  test split.
- **History baselines:** optional Torch GRU diagnostics (0176/0189) are outside
  the dev-only expected-summary runner.
- **Excluded from drone-v0.1:** four-drone collision crossing (0218/0219),
  blocked/local scaffold tasks, delay/bouncing/cost-aware precision tasks,
  geometry/range/wind sweeps, multi-target/assignment/formation, 3D/contact.
- **No factory mixing:** never compare these scores with `factory-v0.19`.

## Version history

- 2026-12-16 — draft scope packaged with splits, runner, expected-summary
  check, and freeze-review evidence; **not frozen**.
