# ADR 0089 — Add a factored local-observation separation policy

- **Status:** accepted; positive factored local-observation BC/DAgger
  separation baseline; all gates pass (0211); no canonical collision physics;
  no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0049, ADR 0067, ADR 0085–0088,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-crossing-swap.md), experiments 0207–0211

## Context

0208's centralized BC failed separation (0.10 success, 0.55 violations) while
DAgger recovered (0.95). It was unclear whether a factored per-drone policy
with local observations could learn crossing separation or whether global
centralized control was necessary.

## Decision

Add a factored local-observation BC/DAgger baseline for
`world.drone.crossing-swap.v1`:

- local observation per drone (11 features): own state 6; target relative
  dx/dy 2; other relative dx/dy masked to zero outside `sensor_range=60` plus
  visibility flag 1; shared `scale=hypot(width, height)`;
- shared per-drone `MLPRegressor(64, 64, max_iter=300, random_state=0)`;
  output 2D action clipped to `[-1, 1]`;
- 20 teacher episodes seeds 31000–31019 (11,704 rows, 2 rows/timestep);
  2 DAgger rounds × 20 episodes seeds 32000 / 33000 blocks (74,506 final rows);
- evaluate independent/teacher/hover/random/local BC/final local DAgger on
  seeds 110150–110169; replay final local DAgger seed 110150;
- no change to canonical world, task contract, or 0208/0210 records.

## Consequences

- Local BC: task success 0.65, violations 0.35, min sep 1.50, score 6.8306,
  733.5 steps — much stronger than centralized BC 0.10 / 0.55 violations.
- Local DAgger round 1: 0.95 success / 0.00 violations / min sep 9.82 / score
  9.9480 / 357.4 steps; round 2 final: 0.90 success / 0.00 violations / min sep
  9.77 / score 9.4460 / 419.1 steps; teacher 1.00 / 0.00 / 9.94 / 10.4491 /
  291.3 steps.
- All eleven gates pass; 50.8 s; replay exact (seed 110150, 1,500 actions,
  hash `616c193c25a63b85f25f56ebac090cc2435d02ec4094765291c5d5a590bc4a78`).
- Local observation with sensor range 60 is sufficient; shared per-drone
  parameters work without identity/role features.
- One geometry/sensor range/threshold; no canonical collision physics and no
  benchmark freeze.

## Alternatives

- **Separate networks per drone.** Rejected for this slice: shared parameters
  test factored symmetry and produce 2 rows per timestep.
- **Always-visible other drone.** Rejected: masking outside sensor range 60
  matches the teacher's avoidance radius and tests local sensing.
- **Canonical collision mechanics.** Still deferred: separate RFC/ADR needed.
- **Freeze a benchmark now.** Rejected: one task/geometry, no expected-summary
  surface.
