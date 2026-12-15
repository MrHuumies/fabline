# ADR 0090 — Audit geometry-shift robustness of the factored local separation policy

- **Status:** accepted; positive factored local-policy geometry generalization
  without coverage training; all gates pass (0212); no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0049, ADR 0067, ADR 0085–0089,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-crossing-swap.md), experiments 0207–0212

## Context

0209 showed the centralized default-trained DAgger policy degrades on boundary
lanes (0.55/0.40), and 0210 fixed that with geometry-coverage training. 0211
introduced a factored shared per-drone local-observation policy that worked on
default geometry (local BC 0.65, DAgger 0.90). Its geometry-shift robustness
was untested.

## Decision

Add a geometry-shift diagnostic for the factored local policy:

- train local BC/DAgger and a centralized default control on default geometry
  with the same 20 teacher + 2 × 20 DAgger protocol (seeds 31000 / 32000 /
  33000);
- local observation 11 features per drone with other masked outside sensor
  range 60; centralized control uses 20-feature `world.observe()`;
- evaluate independent PD, teacher, central DAgger, local BC, local DAgger on
  six variants (default, narrow_lane, edge_lane_low, edge_lane_high, wide_x,
  far_start) × fresh seeds 130150–130169;
- replay final local DAgger on default variant seed 130150;
- no change to canonical world/task/contracts; no canonical collision physics.

## Consequences

- Local DAgger task success: default 0.90, narrow_lane 0.95, edge_lane_low
  0.90, edge_lane_high 0.85, wide_x 1.00, far_start 1.00 — all 0 violations,
  min min separation 8.72 (far_start), 299–479 mean steps.
- Centralized control on edges: 0.55 / 0.40 (mean 0.475) vs local 0.875
  (+0.40); teacher 1.00 everywhere; independent fails 0.00/1.00 all variants.
- Local BC mean 0.325 task success (edge_lane_low 0.00, edge_lane_high 0.15);
  local DAgger mean 0.933, +0.608.
- All ten gates pass; 177.3 s; replay exact (seed 130150, 299 actions, hash
  `e8782e9d23f9d497f0e99275f1f9c4b914585ed23eb61c3b8372cdb90c844e23`).
- One geometry set/sensor range/threshold; centralized control is global-view;
  no benchmark freeze.

## Alternatives

- **Apply geometry-coverage training to the local policy.** Not needed for
  this claim: default-geometry local training already reaches 0.85–1.00 across
  all shifts.
- **Drop the centralized control.** Rejected: the same-run control makes the
  boundary-lane comparison direct and guards against seed drift.
- **Canonical collision physics.** Still deferred: separate RFC/ADR needed.
- **Freeze a benchmark now.** Rejected: fixed six-variant diagnostic, one
  geometry family, no expected-summary/runner surface.
