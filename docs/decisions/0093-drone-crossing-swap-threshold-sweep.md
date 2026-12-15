# ADR 0093 — Sweep separation thresholds for the crossing-swap task

- **Status:** accepted; positive safety-margin diagnostic; all gates pass
  (0215); no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0049, ADR 0067, ADR 0085–0092,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-crossing-swap.md), experiments 0207–0215

## Context

The task-layer crossing-swap contract uses `separation_min=8.0`. Prior
experiments measured min separation at fixed threshold 8; the safety margin
beyond 8 and the failure threshold were unmapped.

## Decision

Add a separation-threshold sweep on `world.drone.crossing-swap.v1`:

- thresholds `(2, 4, 6, 8, 10, 12)`; base separation_min=8; high marker 12;
- train local BC/DAgger as 0211 (11 features, sensor range 60, 20 teacher +
  2 × 20 DAgger episodes, seeds 31000 / 32000 / 33000);
- evaluate independent PD, teacher, local BC, local DAgger once per seed for
  `world_success` and `min_separation`, then recompute task success/violations
  for each threshold from cached outcomes;
- fresh eval seeds 160150–160169; replay local DAgger seed 160150;
- no change to canonical world/task/contracts; no canonical collision physics.

## Consequences

- Margins: teacher min sep 9.80 (mean 11.13); local DAgger min sep 9.64 (mean
  11.07, world success 0.85); local BC min sep 1.57 (world success 0.50);
  independent min sep 0.01–0.42.
- At threshold 8: teacher 1.00 / 0 violations; local DAgger 0.85 / 0.00; BC
  0.50 / 0.50; independent 0.00 / 1.00.
- Thresholds 2–6 preserve teacher 1.00 / local 0.85; threshold 10 gives
  0.85 / 0.65; threshold 12 gives 0.20 / 0.00 with violations 0.80 / 0.85.
- All nine gates pass; 41.2 s; replay exact (seed 160150, 293 actions, hash
  `f08d46b28fe2c9736c3a200eff35283e549ce2c9d0c3679a756f4a57cbae48b2`).
- Task-layer separation coverage is mapped across task audit, scripted and
  learned baselines, geometry/range shifts, local observation, and threshold
  margins; no benchmark freeze.

## Alternatives

- **Raise separation_min to 10 or 12.** Rejected: breaks both scripted and
  learned baselines; current 8 has ~1.6–1.8 margin.
- **Rerun full rollouts per threshold.** Unnecessary: separation threshold
  changes only the success/violation predicate; per-seed min separation and
  world success are deterministic.
- **Canonical collision physics.** Still deferred: separate RFC/ADR needed.
- **Freeze a benchmark now.** Rejected: task-layer diagnostic only, no
  expected-summary/runner surface.
