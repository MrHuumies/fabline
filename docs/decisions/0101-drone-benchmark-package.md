# ADR 0101 — Package draft `drone-v0.1` benchmark runner and freeze review

- **Status:** accepted; initial draft benchmark package implemented; gate
  design/test split revised in ADR 0102; old draft run on 311000–311009
  remains historical evidence (H6 failed); **frozen as `drone-v0.1` by
  ADR 0103** after owner approval
- **Date:** 2026-12-16
- **Related:** RFC 0051, ADR 0067, ADR 0098, ADR 0099, ADR 0100, ADR 0102,
  [benchmark card](../../benchmarks/drone-v0.1/card.md),
  [freeze review](../../benchmarks/drone-v0.1/freeze-review.md),
  [world card](../worlds/drone.md)

## Context

RFC 0051/ADR 0098 fixed the four-task scope for the first drone benchmark but
left splits, budgets, the runner, expected-summary check, task-card alignment,
and the freeze audit open. The project benchmark protocol requires pinned
splits/seeds/budgets, a reproducible runner, an expected summary, and honest
gate reporting before any freeze. The factory `factory-v0.19` benchmark remains
the current frozen benchmark and must not change.

## Decision

Package `drone-v0.1` as a **draft** benchmark:

- **Splits:** disjoint episode-seed ranges: train `[300000, 304000)`,
  validation `310000–310009`, test `311000–311009`; per-task teacher/DAgger
  seed lists and a SHA-256 manifest digest are produced by the runner.
- **Budgets:** compact feedforward MLP baselines (`64×64`, `max_iter=300`,
  `random_state=0`) selected on validation only: gap 5 teacher + 2×5 DAgger;
  random-search 20 + 1×10; noisy-partial-report 5 + 1×5; collision-swap
  20 + 2×20 local BC/DAgger in the canonical collision world.
- **Runner:** `python -m fabline benchmark-drone-v01 --out results/drone-v0.1`
  with `--check-expected benchmarks/drone-v0.1/expected/summary.json`,
  implementing `src/fabline/harness/drone_benchmark.py`.
- **Artifacts:** `benchmarks/drone-v0.1/{benchmark.toml,spec.md,card.md,
  freeze-review.md,expected/summary.json}`, all marked **draft / not frozen**.
- **Baseline dependency policy:** standard expected-summary baselines use
  dev-available sklearn MLPs plus scripted/trivial baselines. Fixed-window GRU
  diagnostics (0176/0189) require the optional `[train]` Torch extra and stay
  documented experiment diagnostics outside the dev-only expected check.
- **No freeze:** record formal draft results honestly; do not lower gates,
  retune on test, or tag a frozen benchmark.

## Consequences

- Draft formal test result: 9 of 10 reference gates pass; all four replays
  exact. **H6 fails**: noisy-partial-report DAgger test success 0.70 vs 0.80
  gate (validation was 1.00). The draft is therefore **not freeze-ready**;
  freeze approval is not requested.
- Expected-summary check and split manifest are documented in the freeze
  review; test seeds 311000–311009 were inspected during the draft run, so any
  future H6 resolution/change requires a new pre-registration and fresh test
  seeds (for example a new test range) before a final freeze.
- `factory-v0.19` and all frozen factory assets are untouched; drone/factory
  scores remain separate.
- Tests cover config/split validation, expected-summary round-trip/compare,
  committed summary shape, and writers; the full draft runner remains a
  documented long check (~minutes on CPU), not a unit-test target.

## Alternatives

- **Lower H6 to 0.70 or change the noisy DAgger budget after seeing test.**
  Rejected: post-test gate/budget tuning violates the benchmark contract.
- **Swap in the Torch GRU baseline to make H6 pass.** Deferred: would require a
  dependency/freeze decision and would still be a post-test baseline change;
  not done in this package.
- **Freeze the draft despite H6 failure.** Rejected: the gate failed on the
  held-out test split; keep draft status and freeze blocked.
- **Omit the noisy-partial-report task now.** Rejected without an owner scope
  decision; RFC 0051 included it.
