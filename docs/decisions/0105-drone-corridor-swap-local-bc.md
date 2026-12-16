# ADR 0105 — Test shared local-view BC/DAgger on four-drone corridor swap

- **Status:** accepted; positive learned multi-drone corridor baseline (0221;
  all 11 gates pass); robust settle-aware teacher selected on validation;
  frozen `drone-v0.1` untouched; no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0050, ADR 0067, ADR 0103, ADR 0104,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-corridor-swap.md), experiments 0219–0221

## Context

0220 added a four-drone corridor-swap task with a scripted settle-aware
teacher, but no learned baseline. The earlier 0219 circular-crossing local
BC/DAgger baseline was mixed (0.75 success vs teacher 0.95, min sep 5.96,
three gates failed). The corridor task needed a learned local baseline and
robust teacher behavior beyond one crossing geometry.

During validation, the 0220 baseline (`settle_radius=5`) exposed a rare
parked-neighbor deadlock on seed 260165 (0.95 teacher success, final distance
3.12); a validation-only 200-seed sweep showed settle 6–10 gives 1.00 success
and zero collisions. `teacher_settle_radius=7.0` was selected on validation
before formal seeds 270150–270169 were inspected; task geometry and canonical
state stayed unchanged.

## Decision

Add experiment/code 0221 with shared local-view BC/DAgger on the corridor task:

- 17-feature per-drone local observation: own state/target (8) plus relative
  position/visibility of the other three drones (9), sensor range 60; shared
  MLP 64×64, max_iter 300.
- Teacher: settle-aware all-pairs `CorridorSwapPD` with
  `teacher_settle_radius=7.0`; canonical collision radius 1.0.
- Training under canonical collision: 20 teacher episodes seeds 31000–31019,
  two DAgger rounds ×20 episodes seeds 32000–32019 and 33000–33019; formal
  fresh seeds 270150–270169.
- Pre-registered 11 gates; no changes to world, frozen `drone-v0.1`, or
  benchmark expected summary; no benchmark freeze.

## Consequences

- Formal 0221: teacher 1.00 success / 0 collisions / min sep 6.97 / score
  10.4183; local BC 0.00 success / 1.00 collisions / min sep 0.086; local
  DAgger 1.00 success / 0 collisions / min sep 6.97 / score 10.4181 / 440.0
  steps. Round 1 is 0.95 success, min sep 4.62; round 2 is 1.00 / 6.97.
  All 11 gates pass.
- Replay exact: seed 270150, 430 actions, hash
  `6361ea5d3b49547f93c3faa872084fbdcf67d999803381ac85b3d29ba5a0ba30`.
- Shared local-view BC/DAgger is validated on a second multi-drone collision
  geometry; BC alone is unsafe and DAgger matches teacher.
- Frozen `drone-v0.1` is unchanged; corridor task remains outside the frozen
  benchmark and is a candidate for a future version.

## Alternatives

- **Keep settle_radius=5 for 0221.** Rejected after validation deadlock; settle
  7 is robust on 200 validation seeds and fresh formal seeds; 0220 geometry is
  unchanged.
- **Retune frozen benchmark or add task to `drone-v0.1`.** Rejected:
  `drone-v0.1` is frozen/immutable; promotion requires a new benchmark version.
- **Add collision-radius/geometry sweep now.** Deferred; task audit and learned
  baseline are complete.
