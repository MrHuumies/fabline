# Benchmark card — drone-v0.1 (draft)

- **Status:** **draft; not frozen** — owner approval required before freeze
- **Version:** 0.1.0
- **Date:** 2026-12-16
- **World:** `drone` world #2, world version `0.1.0`
- **Tier:** control / partial observability / communication / multi-agent collision
- **Plan:** `drone-control-v0.1`
- **Spec:** [`spec.md`](spec.md)
- **Spec TOML:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-drone-v01 --out results/drone-v0.1`
- **Check:** `python -m fabline benchmark-drone-v01 --out results/drone-v0.1 --check-expected benchmarks/drone-v0.1/expected/summary.json`

## What is scoped

Four existing drone task contracts:

| Key | Task ID | Axis | Test seeds |
|---|---|---|---|
| gap-waypoint | `world.drone.gap-waypoint.v1` | local sensing / spatial control | 311000–311009 |
| random-search | `world.drone.random-search.v1` | partial observability / search | 311000–311009 |
| noisy-partial-report | `world.drone.noisy-partial-report.v1` | communication / noise / history | 311000–311009 |
| collision-swap | `world.drone.collision-swap.v1` | multi-agent / canonical collision | 311000–311009 |

Train seeds are derived from `300000+` (teacher and DAgger rounds as pinned in
the spec); validation is `310000–310009`. Splits are disjoint episode-seed
ranges; the split manifest and digest are written by the runner.

## Formal draft result

Draft run on held-out test seeds 311000–311009 (10 seeds/task; split digest
`337d074b2b6eca4b0dbf9fbc1735e4f819c19f19d5dce0cf44f704448be72c49`). **9 of 10
reference gates pass; H6 fails** — noisy-partial-report DAgger test success is
0.70 (<0.80), though validation was 1.00. No gate was lowered and no test
tuning was performed. The draft is therefore **not freeze-ready** and is not
frozen.

| Task | Scripted teacher success | BC success | DAgger success | Replay exact |
|---|---:|---:|---:|---|
| gap-waypoint | 1.00 | 0.70 | 1.00 | yes |
| random-search | 1.00 | 0.20 | 1.00 | yes |
| noisy-partial-report | 1.00 | 0.20 | **0.70 (H6 fail)** | yes |
| collision-swap | 1.00 | 0.20 | 1.00 | yes |

See [`spec.md`](spec.md), [`freeze-review.md`](freeze-review.md), and
`expected/summary.json` for full values and replay hashes. Do not treat these
values as a frozen benchmark release.

## Baselines

Trivial hover/random floors, task-specific scripted references, and compact
feedforward BC/DAgger MLP baselines per task; collision-swap evaluates local
BC/DAgger in the canonical collision world. Optional Torch GRU baselines are
documented in experiments 0176/0189 and excluded from the dev-only expected
check.

## Caveats

- **Draft status / freeze blocked:** H6 fails on the held-out test split
  (noisy-partial-report feedforward DAgger 0.70 <0.80); expected summary is
  draft reference evidence, not an immutable benchmark release.
- **Test seeds used in draft:** 311000–311009 were inspected for this draft
  run; any fix to H6 requires a new pre-registration and fresh test seeds
  before a final freeze.
- **Learned baseline is compact:** feedforward MLP budgets were selected on
  validation seeds; the fixed-window GRU diagnostic (0189) is not in the
  dev-only expected check.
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
