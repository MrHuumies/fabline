# drone-v0.1 benchmark specification

- **Status:** **frozen** — owner approved 2026-12-16 (ADR 0103); revised
  task-validity gates and fresh test seeds per ADR 0102; immutable release
- **Version:** 0.1.0 (frozen 2026-12-16; tag `drone-v0.1`)
- **Date:** 2026-12-16
- **World:** `drone` world #2, world version `0.1.0`
- **Plan:** `drone-control-v0.1`
- **Scope RFC:** [RFC 0051](../../docs/rfcs/0051-drone-benchmark-v0.1.md)
- **Scope ADR:** [ADR 0098](../../docs/decisions/0098-drone-benchmark-scope.md)
- **Package/revision/freeze ADRs:** [ADR 0101](../../docs/decisions/0101-drone-benchmark-package.md),
  [ADR 0102](../../docs/decisions/0102-drone-v01-revision.md),
  [ADR 0103](../../docs/decisions/0103-drone-v01-freeze.md)
- **Runner:** `python -m fabline benchmark-drone-v01 --out results/drone-v0.1`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Check:** `python -m fabline benchmark-drone-v01 --out results/drone-v0.1 --check-expected benchmarks/drone-v0.1/expected/summary.json`
- **Predecessor/factory ladder:** untouched; `factory-v0.19` remains the current frozen benchmark

## Purpose

`drone-v0.1` is the first frozen benchmark for the isolated 2D drone world. It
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

Splits are disjoint episode-seed ranges; no frame splits. Validation seeds
were reserved for budget selection. The initial draft test range
`311000–311009` was inspected and is retired; revision ADR 0102 pinned fresh
test seeds `312000–312009` before the revised expected-summary run.

| Task | Train seed start | Train/DAgger budget | Val seeds | Test seeds |
|---|---:|---|---|---|
| gap-waypoint | 300000 | 5 teacher + 2 × 5 DAgger | 310000–310009 | 312000–312009 |
| random-search | 300000 | 20 teacher + 1 × 10 DAgger | 310000–310009 | 312000–312009 |
| noisy-partial-report | 300000 | 5 teacher + 1 × 5 DAgger | 310000–310009 | 312000–312009 |
| collision-swap | 300000 | 20 teacher + 2 × 20 DAgger | 310000–310009 | 312000–312009 |

All teacher and DAgger seeds fall inside the declared train range
`[300000, 304000)`; the runner's split manifest checks disjointness and records
the per-task seed lists plus a SHA-256 digest.

Learned baselines use `StandardScaler + MLPRegressor(hidden=(64, 64),
max_iter=300, random_state=0)` from the dev dependency set and are reported
as reference results, including negative/mixed results; they are not
method-specific freeze gates. Fixed-window GRU baselines (0176/0189) require
the optional `[train]` extra and remain documented experiment diagnostics, not
part of the dependency-free expected-summary check.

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

Revised per ADR 0102: these gates validate task discrimination, scripted
reference behavior, trivial floors, replay exactness, and splits; learned
BC/DAgger results are reference evidence and are not freeze gates.

| Gate | Threshold |
|---|---|
| H1 gap teacher | local potential-test success ≥0.80, collision ≤0.20 |
| H2 random teacher | sweep success ≥0.80, collision ≤0.20, target hidden at reset 1.0 |
| H3 noisy band | band_noisy success ≥0.80, exactly one report, target hidden at reset 1.0 |
| H4 noisy report gap | no-report success ≤0.20, band_noisy ≥ no-report +0.50 |
| H5 collision active | independent success ≤0.20, collision ≥0.80 |
| H6 collision teacher | separation-aware success ≥0.80, collision ≤0.05 |
| H7 trivial floors fail | hover and random success ≤0.20 on all four tasks |
| H8 replay exact | all four task replays reproduce the recorded state hash |
| H9 splits valid | split digest/seed lists valid and disjoint |

## Expected result

Frozen formal test block on fresh seeds 312000–312009 (10 seeds/task; split
digest
`1649ab71489ede98f76916ccd6aa320c462622ba5d615dba85ace0913aa0c599`).
**All nine task-validity gates pass** and all four replays are exact. Full
machine-readable reference values and replay hashes are in
[`expected/summary.json`](expected/summary.json). The benchmark was frozen on
2026-12-16 after explicit owner approval (ADR 0103); the expected summary is
immutable and changes require a new version.

| Task | Method | Score | Success | Collision/violation | Steps |
|---|---|---:|---:|---:|---:|
| gap-waypoint | local_potential | 10.3692 | 1.00 | 0.00 | 422.7 |
| gap-waypoint | bc | 8.3033 | 0.80 | 0.10 | 640.3 |
| gap-waypoint | dagger | 10.3693 | 1.00 | 0.00 | 419.4 |
| random-search | sweep | 10.3677 | 1.00 | 0.00 | 490.1 |
| random-search | bc | 2.0454 | 0.20 | 0.70 | 1233.2 |
| random-search | dagger | 10.3677 | 1.00 | 0.00 | 506.3 |
| noisy-partial-report | band_noisy | 10.3683 | 1.00 | 0.00 | 1041.5 |
| noisy-partial-report | no_report | 0.3213 | 0.00 | 0.00 | 6000.0 |
| noisy-partial-report | bc | 0.1159 | 0.00 | 0.40 | 6000.0 |
| noisy-partial-report | dagger | 8.3416 | 0.80 | 0.00 | 1922.7 |
| collision-swap | separation_aware | 10.4592 | 1.00 | 0.00 | 291.8 |
| collision-swap | local_bc | 3.3460 | 0.30 | 0.00 | 1171.3 |
| collision-swap | local_dagger | 10.4594 | 1.00 | 0.00 | 296.2 |

Trivial floors (hover/random) and task-specific PD baselines are in
`expected/summary.json`; random-search and noisy-partial-report targets are
hidden at reset on 100% of test seeds, and noisy-partial-report emits exactly
one report. Collision-swap mean min separation: teacher 10.94, local DAgger
11.13, local BC 12.26, independent 0.52. Replay hashes (all exact): gap
`517233fa54bcc344b2baf7cd576b6f0e6587e4c79df9cc906915caaaebb5ac81`,
random-search `1317eef71641a1c7ce149f19b50df3ce5ecf073761f4179f4d59c1724f40d806`,
noisy-partial-report `6b0da625dd44c2ccdd0129d2e4d956523daceda9b89dd75c4fb746ea21ea45f8`,
collision-swap `7da23142f75792569eb462285a6de04cd38fbf0fa1a8a4ffa98eaba93422cdeb`.

Gates: H1–H9 all pass. Learned BC/DAgger results are reported reference
results, including noisy feedforward BC 0.00 / DAgger 0.80, not freeze gates.

## Scope cuts

- **Frozen:** immutable benchmark release version 0.1.0 with tag `drone-v0.1`;
  the expected summary is authoritative frozen reference evidence; changes
  require a new benchmark version; no public leaderboard is implied.
- **Validation metrics are not in expected summary:** validation seeds are
  reserved for budget selection/disjointness; expected summary reports the fixed
  test split.
- **History baselines:** optional Torch GRU diagnostics (0176/0189) are outside
  the dev-only expected-summary runner.
- **Excluded from drone-v0.1:** four-drone collision crossing (0218/0219),
  blocked/local scaffold tasks, delay/bouncing/cost-aware precision tasks,
  geometry/range/wind sweeps, multi-target/assignment/formation, 3D/contact.
- **No factory mixing:** never compare these scores with `factory-v0.19`.

## Draft history

The initial draft run on retired test seeds `311000–311009` failed the old
learned-baseline gate H6 (noisy-partial-report feedforward DAgger 0.70 < 0.80;
validation 1.00). That failure is preserved in ADR 0101/0102 and remains the
reason learned baselines are reported rather than gated in ADR 0102.

## Version history

- 2026-12-16 — draft scope packaged with splits, runner, expected-summary
  check, and freeze-review evidence; **not frozen**.
- 2026-12-16 — ADR 0102 revision: task-validity reference gates, learned
  baselines reported not gated, fresh held-out test seeds `312000–312009`;
  retired `311000–311009`; revised draft passes all nine gates.
- 2026-12-16 — **frozen as `drone-v0.1`** after explicit owner approval
  (ADR 0103); immutable release with tag `drone-v0.1`.
