# ADR 0087 — Audit geometry-shift robustness of the learned separation policy

- **Status:** accepted; mixed robustness diagnostic (interior shifts
  generalize, boundary lanes degrade completion while preserving safety); all
  gates pass (0209); no benchmark freeze
- **Date:** 2026-12-15
- **Related:** RFC 0049, ADR 0067, ADR 0085, ADR 0086,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-crossing-swap.md), experiments 0207–0209

## Context

0208 trained a centralized DAgger separation policy on the default crossing
geometry and reached 0.95 task success / 0 violations. It was not tested under
lane or start-range shifts. This experiment asks whether the learned policy
generalizes to interior geometry shifts and where it breaks.

## Decision

Add a geometry-shift diagnostic for `world.drone.crossing-swap.v1`:

- evaluate fresh 0208-style DAgger policy (default geometry training:
  `world.observe()` 20 features → 4D action, 20 teacher + 2 × 20 DAgger
  episodes) on fresh seeds 130150–130169;
- six fixed variants: `default`, `narrow_lane`, `edge_lane_low`,
  `edge_lane_high`, `wide_x`, `far_start`;
- compare independent PD, separation-aware teacher, BC, and final DAgger;
- replay final DAgger on default variant seed 130150;
- no change to canonical world, task contract, or 0208 records.

## Consequences

- Teacher is 1.00 task success / 0 violations on every variant; independent
  succeeds 0.00 with 1.00 violations on every variant.
- DAgger: default 0.90, narrow_lane 0.90, edge_lane_low 0.55, edge_lane_high
  0.40, wide_x 0.90, far_start 0.90 — 0 violations on all six and min min
  separation 8.28 on far_start (above 8.0 threshold).
- BC is weak everywhere (0.00–0.30 task success, 0.45–0.55 violations).
- Edge lanes fail by completion/time (0.55/0.40 success, 854/1039 mean steps),
  not by separation violation.
- All nine gates pass; 104.0 s; replay exact (seed 130150, 1,500 actions, hash
  `1c5b23517f9ec25b9001cf7bde20d676909e6a94fb1f644633d861c8e853de0d`).
- One centralized global-view policy, one separation threshold, task-layer
  only; no canonical collision physics.
- No benchmark freeze.

## Alternatives

- **Retrain a separate policy per geometry.** Rejected for this diagnostic:
  the question is zero-shot geometry generalization.
- **Include very close starts.** Omitted because the scripted teacher with
  avoid radius 60 fails to complete them; not a valid teacher-valid variant.
- **Tune the model/geometry grid on eval seeds.** Rejected: violates the
  pre-registration.
- **Freeze a benchmark now.** Rejected: one task/threshold, boundary-lane
  weakness remains, no expected-summary/runner surface.
