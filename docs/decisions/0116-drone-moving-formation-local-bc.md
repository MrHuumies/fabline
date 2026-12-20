# ADR 0116 — Test shared local-view BC/DAgger on moving-formation convoy

- **Status:** accepted; **positive learned local-view baseline + neutral
  phase-aware feature ablation** (0232; all 12 gates pass; plain 17-feature
  local DAgger 1.00 task/world success matching the moving teacher; local BC
  fails; 20-feature phase-aware ablation also 1.00 but no meaningful gain; no
  benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-20
- **Related:** RFC 0046, RFC 0048, RFC 0050, ADR 0067, ADR 0115,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0225, 0231

## Context

0231 introduced `world.drone.moving-formation.v1` and validated a scripted
moving-slot formation teacher (1.00 task/world success, zero
collisions/violations) but left the learned baseline open. 0225 showed that a
shared 17-feature local-view BC/DAgger policy learns the static formation-convoy
task and that phase/target-center features add no benefit there. Moving
formation additionally requires tracking a translating target center, so the
natural question was whether the same shared local view learns the moving task
and whether canonical phase/target-center features help.

A disclosed pilot on validation seeds 500150–500169 compared the existing
17-feature local view with the 20-feature phase-aware ablation under the same
20 teacher + 2 × 20 DAgger budget. Both BC policies failed; local DAgger reached
1.00 success/0 collisions/0 violations/min sep 9.91, while phase DAgger reached
0.95 success/0.05 collisions/min sep 0.99. The formal pre-registration therefore
made local DAgger primary and phase-aware a control ablation, fixing fresh
formal seeds 510150–510169.

## Decision

Add experiment/code 0232 with:

- Task contract `world.drone.moving-formation.v1` unchanged from 0231
  (moving targets with velocity `(0.6,0)`, formation radius ≤11.0, corridor band
  `|y-lane_y|≤20.0`, canonical collision radius 1.0).
- Primary policy: shared 17-feature local-view BC/DAgger, sensor range 60,
  shared 64×64 MLP (StandardScaler, max_iter 300, random_state 0), trained
  under canonical collision on 20 teacher episodes seeds 31000–31019 + 2 × 20
  DAgger episodes seeds 32000–32019 / 33000–33019.
- Phase-aware ablation: same budget/seeds/student loop with 20 features (17
  local + normalized tick + moving target-center offset x/y); treated as a
  neutral control ablation, not a superiority claim.
- Pre-registered H1–H12; evaluate independent PD, moving teacher, hover, random,
  local BC, local DAgger, phase BC, and phase DAgger on fresh seeds
  510150–510169; replay local DAgger seed 510150.
- No world task/canonical collision changes; frozen `drone-v0.1` untouched; no
  benchmark freeze.

## Consequences

- Formal 0232: local DAgger 1.00 task/world success / 0 collisions / 0
  formation violations / 0 corridor violations / min sep 9.90 / peak formation
  radius 10.53 / 376.4 steps / score 10.2617, matching the moving teacher
  (1.00 / 1.00 / 0 / 0 / 0 / 10.12 / 10.05 / 374.8 / 10.2616). Local BC fails
  (0.00 success / 0.80 collisions / 1.00 violations / peak 76.24).
- Phase-aware DAgger also reaches 1.00 task/world success / 0 collisions / 0
  violations / min sep 10.00 / peak 10.39 / 373.9 steps / score 10.2615; BC
  0.00 success / 0.90 collisions. Formal differences versus plain local DAgger
  are tiny and mixed (pilot phase DAgger was weaker at 0.95/0.05 collisions), so
  no phase-feature gain is claimed.
- Independent PD collides 1.00 and dies; hover/random fail. All twelve gates
  pass; `positive = true`.
- Replay exact: local DAgger seed 510150, 377 actions, hash
  `dafd04679b0e22763f4d75210878e2c5f0184aaf909588501a0d0a52f2bc7ecb`.
- Training/eval 216.9 s; rows local 30,000/176,500, phase 30,000/171,316; 20
  eval seeds × 8 policies.
- Shared local-view BC/DAgger is a valid learned moving-formation baseline;
  DAgger is required, phase-aware extra features are neutral at this
  representation/budget, and 0231's scripted task audit remains unchanged.

## Alternatives

- **Make phase-aware primary / require phase superiority.** Rejected: pilot
  showed it weaker; formal is a near-tie with no meaningful gain, so plain local
  view stays primary.
- **Use centralized global `world.observe()`.** Deferred; plain local view
  already reaches teacher parity.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable;
  any promotion requires a future benchmark version.
