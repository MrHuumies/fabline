# ADR 0103 — Freeze `drone-v0.1` benchmark

- **Status:** accepted; **`drone-v0.1` frozen** on 2026-12-16 with explicit
  owner approval
- **Date:** 2026-12-16
- **Related:** RFC 0051, ADR 0067, ADR 0098, ADR 0101, ADR 0102,
  [benchmark card](../../benchmarks/drone-v0.1/card.md),
  [spec](../../benchmarks/drone-v0.1/spec.md),
  [freeze review](../../benchmarks/drone-v0.1/freeze-review.md),
  [world card](../worlds/drone.md)
- **Predecessor/factory ladder:** `factory-v0.19` remains the current frozen
  factory benchmark; factory and drone scores are never mixed

## Context

The revised `drone-v0.1` draft (ADR 0102) uses four existing drone task
contracts, fresh train/validation/test episode-seed splits, compact
feedforward reference baselines, and task-validity/scripted/trivial reference
gates H1–H9. The revised formal test block on fresh seeds `312000–312009`
(split digest
`1649ab71489ede98f76916ccd6aa320c462622ba5d615dba85ace0913aa0c599`)
passes all nine gates and all four exact replay checks. The `--check-expected`
rerun exits 0 with 0 mismatches; the full local test suite, ruff, mypy, link
check, smoke, and public export/scrub gate passed.

The human owner explicitly approved the freeze. The retired initial draft
test split `311000–311009` and its old H6 failure remain documented history in
ADR 0101/0102 and are not part of the frozen contract.

## Decision

Freeze **`drone-v0.1`** as version `0.1.0` of the isolated world #2 benchmark:

- status is `frozen` in `benchmark.toml`, `card.md`, `spec.md`,
  `freeze-review.md`, and `expected/summary.json`;
- pin all four tasks and versions (`gap-waypoint` 0.1.0, `random-search`
  0.1.0, `noisy-partial-report` 0.1.0, `collision-swap` 0.1.1), train range
  `[300000, 304000)`, validation `310000–310009`, test `312000–312009`,
  compact budgets, reference baselines, metrics, gates H1–H9, and exact
  expected-summary check;
- tag the release `drone-v0.1` in private and public repositories;
- keep `factory-v0.19` and all frozen factory assets untouched; never mix
  drone and factory scores;
- any change to tasks, splits, seeds, budgets, gates, or expected summary
  requires a new benchmark version and new pre-registration; no silent edits.

## Consequences

- `drone-v0.1` is the first frozen drone benchmark; status and freeze review
  record owner approval, split digest, replay hashes, and 0-mismatch check.
- All nine task-validity gates pass; learned BC/DAgger values remain reported
  reference evidence, including noisy feedforward BC 0.00 / DAgger 0.80.
- Package version `0.20.0` and tag `drone-v0.1` distinguish benchmark release
  from package release; factory benchmark `factory-v0.19` remains unchanged.
- Historical draft material (old test `311000–311009`, old H6 gate failure)
  stays documented and non-frozen provenance only.

## Alternatives

- **Keep draft status despite owner approval.** Rejected: explicit owner
  approval and complete audit evidence satisfy freeze conditions.
- **Continue tuning gate/baselines before freeze.** Rejected: revised
  task-validity gates are pre-registered and all nine gates plus expected
  check pass on fresh test seeds.
- **Include optional Torch GRU baselines in the frozen expected summary.**
  Rejected for `drone-v0.1`: keeps dev-only expected check dependency-free;
  recurrent diagnostics remain documented experiments for a future version.
