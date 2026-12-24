# ADR 0133 — Package draft `drone-v0.2` three-task multi-agent benchmark

- **Status:** accepted scope (RFC 0054 approved 2026-12-25); draft package
  implemented; formal fresh test block on seeds 328000–328009 passes all nine
  reference gates and exact replays; expected-summary check 0 mismatches;
  pre-freeze audit complete; **frozen 2026-12-25 by ADR 0134** (tag
  `drone-v0.2`)
- **Date:** 2026-12-25
- **Related:** RFC 0054, RFC 0051, RFC 0050, ADR 0067, ADR 0098,
  ADR 0101–0103, ADR 0131, ADR 0132, ADR 0134,
  [benchmark pre-registration](../../benchmarks/drone-v0.2/preregistration.md),
  [benchmark.toml](../../benchmarks/drone-v0.2/benchmark.toml),
  [world card](../worlds/drone.md)

## Context

The first frozen drone benchmark `drone-v0.1` (2026-12-16, ADR 0103) covers
four two-drone/partial-observability/collision tasks. Experiments 0220–0248
added three strong four-drone multi-agent tasks with canonical collision and
task-layer corridor/formation constraints. RFC 0054 proposed a bounded
three-task fixed-geometry `drone-v0.2` suite; the owner approved the scope,
fresh seed ranges, task-validity reference-gate protocol, and no-freeze-until-
approval rule on 2026-12-25.

## Decision

Package `drone-v0.2` as a **draft** benchmark:

- **Tasks:** `world.drone.corridor-swap.v1` v0.1.3,
  `world.drone.formation-convoy.v1` v0.1.6,
  `world.drone.moving-formation.v1` v0.1.0; fixed default geometry/velocity,
  canonical collision radius 1.0; no canonical world/physics changes.
- **Splits:** train `[320000, 324000)`, validation `326000–326009`, fresh
  test `328000–328009`; per-task 20 teacher seeds + 2 × 20 DAgger seeds;
  split manifest digest in runner/expected summary.
- **Baselines:** hover, seeded random, independent PD, task-specific scripted
  teacher, generic separation-aware/avoidance where task cards define it, and
  compact 17-feature local-view BC/DAgger MLP references
  (`StandardScaler+MLP(64,64,max_iter=300,random_state=0)`, sensor range 60,
  20 teacher + 2 × 20 DAgger episodes per task).
- **Reference gates H1–H9:** corridor teacher/collision active; formation
  teacher/avoidance fails; moving teacher/avoidance fails; trivial floors
  fail; replay exact; splits valid. Learned BC/DAgger are reported reference
  results, not gates (same protocol as revised `drone-v0.1`).
- **Runner/package:** `python -m fabline benchmark-drone-v02 --out
  results/drone-v0.2` / `--check-expected`; `benchmarks/drone-v0.2/`
  `benchmark.toml`, `preregistration.md`, `spec.md`, `card.md`,
  `freeze-review.md`, `expected/summary.json`.
- **No freeze:** formal fresh test run on 328000–328009, expected-summary
  check, freeze audit, and explicit owner approval are required before status
  flips to frozen or a tag is created. `drone-v0.1`, `factory-v0.19`, and all
  frozen assets stay untouched; drone scores never mix with factory scores.

## Pre-registration disclosure

A 1-seed runner smoke with tiny budgets (`hidden=8`, `max_iter=10`, 1
training episode, 0 DAgger, evaluation seed 328000) was used during code
implementation to validate runner wiring and gate booleans before formal
preregistration; no full formal metric values were inspected. The formal test
block covers all seeds 328000–328009 with pinned budgets and will be reported
honestly; no gates/budgets/task contracts will be tuned after seeing it.

## Consequences

- Draft benchmark package, runner, split manifest, expected-summary tooling,
  tests, and docs were pre-registered before the fresh formal draft run.
- Formal fresh draft test block (seeds 328000–328009; 10 seeds/task) passes all
  nine reference gates and all three exact replays: corridor-swap teacher 1.00
  / 0 collisions / min sep 7.23, local DAgger 1.00 / 0 / 5.51; formation
  teacher 1.00 / 0 collisions / 0 formation+corridor violations / min sep 9.37,
  local DAgger 1.00 / 0 / 0 / 8.96, generic separation-aware 0.00 / violation
  1.00; moving teacher 1.00 / 0 / 0 / 10.03, local DAgger 1.00 / 0 / 0 / 9.58,
  generic avoidance 0.00 / violation 1.00; local BC reference weak (0.00 /
  0.20 / 0.00); trivial floor 0.00. Split digest
  `6b6caedf2a6832822dbedc4f1feaf666f661b40bbdb17b57f880b0d367ac9118`; replay
  hashes and full expected summary are in `benchmarks/drone-v0.2/expected/summary.json`.
- Expected-summary rerun check (`benchmark-drone-v02 --out
  results/drone-v0.2-check --check-expected
  benchmarks/drone-v0.2/expected/summary.json`) exited 0 with 0 mismatches,
  9/9 gates true, `draft=true`, `frozen=false`. Full local tests/ruff/mypy/
  smoke/links and frozen `drone-v0.1` + `factory-v0.19` expected checks pass;
  pre-freeze audit recorded in `docs/audits/2026-12-25-drone-v02-freeze-audit.md`.
- Formal results and freeze-review evidence are recorded in
  `benchmarks/drone-v0.2/`; status remained `draft` until explicit owner
  approval and was then frozen by ADR 0134 with tag `drone-v0.2`.
- RFC 0054 exclusions (prediction tasks, crossing-swap task-layer separation,
  four-drone collision crossing, robustness sweeps, 3D) remain out of scope.
- Audit follow-up AUD-006 was fixed docs-only; AUD-007 is accepted manual CI
  policy; local `audit_quick.py --full` and a freeze audit are required before
  requesting freeze approval.

## Alternatives

- **Extend frozen `drone-v0.1` in place.** Rejected: frozen benchmarks are
  immutable; new tasks/seeds require a new version.
- **Include prediction tasks (0242/0248) in v0.2.** Rejected: different metric
  family, linear saturation (0242), and mixed OOD result (0248).
- **Freeze directly on fresh test run.** Rejected: owner approval requires a
  freeze audit and explicit request.
