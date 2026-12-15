# ADR 0086 — Add a learned separation baseline on crossing-swap

- **Status:** accepted; positive BC/DAgger separation baseline; all gates pass
  (0208); no canonical collision physics; no benchmark freeze
- **Date:** 2026-12-15
- **Related:** RFC 0049, ADR 0067, ADR 0085,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-crossing-swap.md), experiments 0207–0208

## Context

RFC 0049 opened a task-layer pairwise separation constraint and 0207 gave a
positive scripted task audit (separation-aware 1.00 / 0 violations; independent
0.00 / 1.00 violations). There was no learned separation baseline.

## Decision

Add a centralized BC/DAgger baseline for `world.drone.crossing-swap.v1`:

- teacher: separation-aware PD from 0207;
- observation `world.observe()` (20 features) → 4D action; `StandardScaler` +
  `MLPRegressor(hidden=(64, 64), max_iter=300, random_state=0)`; actions
  clipped to `[-1, 1]`;
- BC: 20 teacher episodes seeds 31000–31019; DAgger: 2 rounds × 20 student
  rollouts with teacher labels on seeds 32000–33019;
- evaluate 20 seeds plus independent/teacher/hover/random baselines; replay
  final DAgger policy on seed 110150; no world/state/task change and no
  canonical collision physics.

## Consequences

- 0208: BC task success 0.10, violations 0.55, min sep 0.01, score 1.0042,
  1,382.8 steps; DAgger round 1 0.25 success / 0 violations / min sep 8.37;
  DAgger round 2 0.95 success / 0.00 violations / min sep 9.90 / score 9.9476
  / 368.8 steps; teacher 1.00 / 0.00 / 9.94 / 10.4491 / 291.3 steps.
- All nine gates pass; 5,852 teacher rows and 52,821 final DAgger rows; 48.1 s;
  replay exact (294 actions, hash
  `be91ab9381f07c32d55628f56b1eb46eeec2c47f024242e652f07cb03a51269d`).
- BC fails separation; DAgger is required to recover near-teacher passing.
- Residual gap: 0.05 task success, 0.50 score, +78 steps vs teacher; centralized
  global observation only.
- Task-layer separation only; no benchmark freeze.

## Alternatives

- **Tune BC/teacher until BC passes.** Rejected: the experiment isolates the
  BC/DAgger gap; tuning on test would violate the pre-registration.
- **Per-drone factored/local policy immediately.** Deferred to a follow-up.
- **Canonical collision mechanics.** Still deferred: requires a separate
  RFC/ADR and canonical state changes.
- **Freeze a benchmark now.** Rejected: one task/lane/threshold, central
  scripted teacher and learned baseline, no expected-summary/runner surface.
