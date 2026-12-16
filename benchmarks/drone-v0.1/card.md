# Benchmark card — drone-v0.1

- **Status:** **frozen** — owner approved 2026-12-16 (ADR 0103); revised
  task-validity gates and fresh test seeds per ADR 0102; all nine gates pass
- **Version:** 0.1.0 (frozen 2026-12-16; tag `drone-v0.1`)
- **Date:** 2026-12-16
- **World:** `drone` world #2, world version `0.1.0`
- **Tier:** control / partial observability / communication / multi-agent collision
- **Plan:** `drone-control-v0.1`
- **Spec:** [`spec.md`](spec.md)
- **Spec TOML:** [`benchmark.toml`](benchmark.toml)
- **Revision ADR:** [ADR 0102](../../docs/decisions/0102-drone-v01-revision.md)
- **Freeze ADR:** [ADR 0103](../../docs/decisions/0103-drone-v01-freeze.md)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-drone-v01 --out results/drone-v0.1`
- **Check:** `python -m fabline benchmark-drone-v01 --out results/drone-v0.1 --check-expected benchmarks/drone-v0.1/expected/summary.json`

## What is scoped

Four existing drone task contracts:

| Key | Task ID | Axis | Test seeds |
|---|---|---|---|
| gap-waypoint | `world.drone.gap-waypoint.v1` | local sensing / spatial control | 312000–312009 |
| random-search | `world.drone.random-search.v1` | partial observability / search | 312000–312009 |
| noisy-partial-report | `world.drone.noisy-partial-report.v1` | communication / noise / history | 312000–312009 |
| collision-swap | `world.drone.collision-swap.v1` | multi-agent / canonical collision | 312000–312009 |

Train seeds are derived from `300000+` (teacher and DAgger rounds as pinned in
the spec); validation is `310000–310009`. Splits are disjoint episode-seed
ranges; the split manifest and digest are written by the runner. The retired
initial draft test range `311000–311009` is preserved in draft history
(ADR 0101/0102).

## Formal frozen result

Frozen formal run on fresh held-out test seeds 312000–312009 (10 seeds/task;
split digest
`1649ab71489ede98f76916ccd6aa320c462622ba5d615dba85ace0913aa0c599`). **All
nine task-validity reference gates pass** and all four replay checks are exact.
The benchmark was frozen on 2026-12-16 after explicit owner approval (ADR
0103); the expected summary is immutable and changes require a new version.

| Task | Scripted teacher success | BC success | DAgger success | Replay exact |
|---|---:|---:|---:|---|
| gap-waypoint | 1.00 | 0.80 | 1.00 | yes |
| random-search | 1.00 | 0.20 | 1.00 | yes |
| noisy-partial-report | 1.00 | 0.00 | 0.80 | yes |
| collision-swap | 1.00 | 0.30 | 1.00 | yes |

Learned BC/DAgger results are reported reference evidence, not freeze gates;
the old initial-draft H6 failure on retired seeds 311000–311009 remains
documented history (ADR 0102). See [`spec.md`](spec.md),
[`freeze-review.md`](freeze-review.md), and `expected/summary.json` for full
values and replay hashes. Do not treat these values as a frozen benchmark
release.

## Baselines

Trivial hover/random floors, task-specific scripted references, and compact
feedforward BC/DAgger MLP baselines per task; collision-swap evaluates local
BC/DAgger in the canonical collision world. Optional Torch GRU baselines are
documented in experiments 0176/0189 and excluded from the dev-only expected
check.

## Caveats

- **Frozen status:** all nine revised task-validity gates pass; the expected
  summary is frozen reference evidence and immutable; changes require a new
  benchmark version. The retired initial-draft test split `311000–311009` and
  old H6 failure remain in ADR 0101/0102 history.
- **Learned baseline is compact reference evidence:** feedforward MLP budgets
  were selected on validation seeds and are not freeze gates (noisy
  feedforward BC 0.00 / DAgger 0.80 on test); the fixed-window GRU diagnostic
  (0189) is outside the dev-only expected check.
- **No factory mixing:** separate world and benchmark; never compare to
  `factory-v0.19`.
- **Validation not in expected summary:** validation seeds are used for budget
  selection/disjointness only; expected summary reports test seeds.
- **Excluded content:** four-drone collision crossing (0218/0219),
  delay/bouncing/cost-aware precision, geometry/range/wind sweeps,
  multi-target/assignment/formation, and 3D/contact.
- **Partial observability scope:** random-search and noisy-partial-report are
  fixed layout/noise regimes, not general search or communication benchmarks.
- **No PPO/SAC baseline:** optional for the first draft and not included; state
  this explicitly when comparing RL methods.
- **Human data / renderer:** viewer/replay player (`drone-render`) and
  single-drone human recorder (`drone-play`) are separate clients; human data
  is not part of the expected summary or benchmark scoring.

## Changelog

- 2026-12-16 — draft `drone-v0.1` packaged (scope RFC 0051, ADR 0098/0101);
  runner, splits, expected-summary check, and freeze-review evidence; **not
  frozen**.
- 2026-12-16 — ADR 0102 revision: task-validity gates, learned baselines
  reported not gated, fresh test seeds `312000–312009`; revised draft passes
  all nine gates; old draft H6 failure preserved.
- 2026-12-16 — **frozen as `drone-v0.1`** after explicit owner approval
  (ADR 0103); status, expected summary, and tag `drone-v0.1` recorded.
