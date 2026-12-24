# ADR 0134 — Freeze `drone-v0.2` benchmark

- **Status:** accepted; **`drone-v0.2` frozen** on 2026-12-25 with explicit
  owner approval
- **Date:** 2026-12-25
- **Related:** RFC 0054, ADR 0067, ADR 0098, ADR 0101–0103, ADR 0133,
  [benchmark card](../../benchmarks/drone-v0.2/card.md),
  [spec](../../benchmarks/drone-v0.2/spec.md),
  [freeze review](../../benchmarks/drone-v0.2/freeze-review.md),
  [pre-freeze audit](../audits/2026-12-25-drone-v02-freeze-audit.md),
  [world card](../worlds/drone.md)
- **Predecessors/factory ladder:** frozen `drone-v0.1` remains immutable;
  `factory-v0.19` remains the current frozen factory benchmark; drone and
  factory scores are never mixed

## Context

The draft `drone-v0.2` package (ADR 0133) pre-registered three fixed-geometry
four-drone tasks (`corridor-swap` v0.1.3, `formation-convoy` v0.1.6,
`moving-formation` v0.1.0), splits train `[320000, 324000)`, validation
`326000–326009`, fresh test `328000–328009`, compact local-view BC/DAgger
reference baselines, and task-validity reference gates H1–H9. The formal fresh
draft block passed all nine gates and all three exact replay checks; the
expected-summary check exited 0 with 0 mismatches and `draft=true`,
`frozen=false`. The pre-freeze audit (`docs/audits/2026-12-25-drone-v02-freeze-audit.md`)
recorded no blockers/highs/mediums, and full local tests, lint, types, links,
smoke, frozen `drone-v0.1`/`factory-v0.19` checks, and public export/scrub
passed. The human owner explicitly approved freezing on 2026-12-25.

## Decision

Freeze **`drone-v0.2`** as version `0.2.0` of the isolated world #2 benchmark:

- status is `frozen` in `benchmark.toml`, `card.md`, `spec.md`,
  `freeze-review.md`, `expected/summary.json`, and the runner constant;
- pin all three tasks/versions (corridor-swap 0.1.3, formation-convoy 0.1.6,
  moving-formation 0.1.0), train range `[320000, 324000)`, validation
  `326000–326009`, test `328000–328009`, fixed default geometry/velocity,
  canonical collision radius 1.0, compact budgets, 17-feature local BC/DAgger
  references, metrics, gates H1–H9, and exact expected-summary check;
- tag the release `drone-v0.2` in private and public repositories;
- keep `drone-v0.1`, `factory-v0.19`, and all earlier frozen assets untouched;
  never mix drone and factory scores;
- any change to tasks, splits, seeds, budgets, gates, or expected summary
  requires a new benchmark version and new pre-registration; no silent edits.

## Consequences

- `drone-v0.2` is the second frozen drone benchmark (first four-drone
  formation/corridor suite); status and freeze review record owner approval,
  split digest
  `6b6caedf2a6832822dbedc4f1feaf666f661b40bbdb17b57f880b0d367ac9118`, replay
  hashes, and 0-mismatch check.
- All nine task-validity gates pass on fresh test seeds 328000–328009; teacher
  and local DAgger reach 1.00 task/world success with 0 collisions/violations
  on all three tasks; local BC remains weak reference evidence (0.00 / 0.20 /
  0.00); learned values are not freeze gates.
- Package version remains `0.20.0`; benchmark version `0.2.0` and tag
  `drone-v0.2` distinguish the benchmark release from the package release.
- Robustness sweeps and prediction tasks remain outside `drone-v0.2`; frozen
  `drone-v0.1` and `factory-v0.19` remain unchanged.

## Alternatives

- **Keep draft status despite owner approval.** Rejected: explicit owner
  approval and complete freeze audit/check evidence satisfy freeze conditions.
- **Retune learned baselines or add gates before freeze.** Rejected:
  task-validity reference gates are pre-registered and already pass; learned
  BC/DAgger values remain reported reference results.
- **Extend `drone-v0.1` in place.** Rejected: frozen benchmarks are immutable;
  new tasks/seeds require a new version.
