# ADR 0109 — Test shared local-view BC/DAgger on formation-convoy corridor

- **Status:** accepted; **positive learned local-view baseline + negative
  feature-ablation result** (0225; all 12 gates pass; plain 17-feature local
  DAgger 1.00 success matching teacher; 20-feature phase-aware ablation also
  1.00 but no benefit; BC fails; no benchmark freeze; frozen `drone-v0.1`
  untouched)
- **Date:** 2026-12-17
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0108,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-formation-convoy.md), experiments 0221, 0224

## Context

0224 introduced `world.drone.formation-convoy.v1` and validated a scripted
slot-tracking teacher (1.00 task/world success, zero collisions/violations) but
left the learned baseline open. The formation teacher action depends on
progress phase and target-center geometry, so the natural question was whether
a shared local-view policy can learn the task and whether adding canonical
phase/target-center features is needed.

A disclosed pilot on validation seeds 350150–350169 compared the existing
17-feature local view with a 20-feature phase-aware ablation (adding
`tick / max_steps` and target-center offset x/y) under the same 20 teacher +
2 × 20 DAgger budget. Both BC policies failed, both DAgger policies reached
1.00 success with zero collisions/violations, and phase-aware features gave no
gain over plain local view. The formal pre-registration therefore made local
DAgger primary and phase-aware a control ablation, fixing fresh formal seeds
360150–360169.

## Decision

Add experiment/code 0225 with:

- Task contract `world.drone.formation-convoy.v1` unchanged from 0224
  (formation radius `<=11.0`, corridor band `|y-lane_y|<=20.0`, canonical
  collision radius 1.0).
- Primary policy: shared 17-feature local-view BC/DAgger, sensor range 60,
  shared 64×64 MLP (StandardScaler, max_iter 300, random_state 0), trained
  under canonical collision on 20 teacher episodes seeds 31000–31019 + 2 × 20
  DAgger episodes seeds 32000–32019 / 33000–33019.
- Phase-aware ablation: same budget/seeds/student loop with 20 features (17
  local + normalized tick + target-center offset x/y); treated as a neutral
  control ablation, not a superiority claim.
- Pre-registered H1–H12; evaluate independent PD, teacher, hover, random, local
  BC, local DAgger, phase BC, and phase DAgger on fresh seeds 360150–360169;
  replay local DAgger seed 360150.
- No world task/canonical collision changes; frozen `drone-v0.1` untouched; no
  benchmark freeze.

## Consequences

- Formal 0225: local DAgger 1.00 task/world success / 0 collisions / 0
  formation violations / 0 corridor violations / min sep 9.06 / peak formation
  radius 8.96 / 467.3 steps / score 10.3714, matching teacher 1.00 / 0 / 0 / 0
  / 9.31 / 8.89 / 468.8 / 10.3711. Local BC 0.05 task success / 0.40
  collisions / 0.95 violations / peak formation radius 50.89.
- Phase-aware DAgger also 1.00 task/world success / 0 collisions / 0
  violations, but min sep 8.59 / peak 8.90 / 471.3 steps / score 10.3711:
  **no benefit over local view**, and phase BC 0.00 success / 0.90 collisions.
- Independent PD collides 1.00 and dies; hover/random fail. All twelve gates
  pass; `positive = true`.
- Replay exact: local DAgger seed 360150, 468 actions, hash
  `6b2ef666fc0aa3e52751300faef8838ff3d666826c1602aa4f983feb71d09a46`.
- Training/eval 272.5 s; rows local 37,492/193,788, phase 37,492/193,076; 20
  eval seeds × 8 policies.
- Shared local-view BC/DAgger is a valid learned formation-convoy baseline;
  DAgger is required, phase-aware extra features add no benefit at this
  representation/budget, and 0224's scripted task audit remains unchanged.

## Alternatives

- **Make phase-aware primary / require phase superiority.** Rejected: pilot
  showed no benefit; formal pre-registration disclosed this and treated phase
  as a control ablation.
- **Use centralized global `world.observe()`.** Deferred; plain local view
  already reaches teacher parity.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable;
  any promotion requires a future benchmark version.
