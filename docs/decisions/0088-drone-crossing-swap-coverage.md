# ADR 0088 — Use geometry-coverage DAgger to recover boundary-lane separation

- **Status:** accepted; positive geometry-coverage recovery; all gates pass
  (0210); no canonical collision physics; no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0049, ADR 0067, ADR 0085–0087,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-crossing-swap.md), experiments 0207–0210

## Context

0209 showed the default-trained DAgger separation policy generalizes to
interior geometry shifts (0.90 success, 0 violations) but degrades on boundary
lanes (edge_lane_low 0.55, edge_lane_high 0.40, still 0 violations). The
question is whether training across the geometry variants recovers boundary
lanes without sacrificing interior behavior or safety.

## Decision

Add a geometry-coverage DAgger diagnostic for
`world.drone.crossing-swap.v1`:

- control: 0208 protocol on default geometry (20 teacher + 2 × 20 DAgger
  episodes, seeds 31000 / 32000 / 33000);
- coverage: 48 teacher + 2 × 48 DAgger episodes cycling through all six
  geometry variants (`default`, `narrow_lane`, `edge_lane_low`,
  `edge_lane_high`, `wide_x`, `far_start`), same seeds/model;
- evaluate independent, teacher, control DAgger, coverage BC, coverage DAgger
  on fresh seeds 130150–130169 per variant;
- replay coverage DAgger on default variant seed 130150;
- no change to canonical world/task/contracts; no canonical collision physics.

## Consequences

- Coverage DAgger: 1.00 task success / 0 violations on all six variants; min
  separation 8.85–10.25; scores 10.45–10.58 and 299–323 steps (teacher-level).
- Control DAgger: 0.90 interior, 0.55 edge_lane_low, 0.40 edge_lane_high;
  coverage raises edge mean from 0.475 to 1.00 (+0.525).
- Coverage BC: 0.10–0.35 task success, 0.30–0.65 violations; DAgger remains
  required.
- Independent fails all variants (0.00 / 1.00 violations); teacher 1.00 all.
- All ten gates pass; 14,254 teacher / 90,360 final DAgger rows; 146.9 s;
  replay exact (323 actions, hash
  `724d588d9ed55f8c998d4521eb2fc9b53d4fbaa42bedabfba08f90a5e023409e`).
- One centralized global-view policy, fixed six-variant set, task-layer
  separation only; no benchmark freeze.

## Alternatives

- **Train only on edge lanes.** Rejected: the curriculum uses all six variants
  so interior behavior is preserved and measured, not assumed.
- **Tune the model/budget per variant.** Rejected: the hypothesis is geometry
  coverage under the same learner; per-variant tuning would hide the effect.
- **Canonical collision mechanics.** Still deferred: requires a separate
  RFC/ADR and canonical state changes.
- **Freeze a benchmark now.** Rejected: fixed six-variant diagnostic, one
  centralized policy, no expected-summary/runner surface.
