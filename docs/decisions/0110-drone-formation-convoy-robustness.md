# ADR 0110 — Test geometry-shift robustness of formation-convoy local policy

- **Status:** accepted; **mixed** result (0226; H6 constraints preserved fails;
  9 of 10 gates pass); lane and formation-radius shifts transfer with zero
  collisions/violations, but travel-span shifts break the formation-radius
  constraint; no gates lowered; no retuning; frozen `drone-v0.1` untouched; no
  benchmark freeze
- **Date:** 2026-12-17
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0108, ADR 0109,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-formation-convoy.md), experiments 0222,
  0224–0226

## Context

0225 validated a shared 17-feature local-view DAgger policy on the default 0224
formation-convoy corridor geometry (formal seeds 360150–360169: 1.00
task/world success / 0 collisions / 0 formation+corridor violations / min sep
9.06 / score 10.3714, matching teacher). The task needed a geometry-shift
robustness audit across lane, travel-span, and formation-radius variants,
analogous to 0209/0212/0222 on earlier drone tasks.

A disclosed pilot on validation seeds 370150–370169 used seven fixed variants
and showed lane/formation-radius shifts preserved success and constraints while
travel shifts broke the formation-radius constraint with zero collisions
(`wide_travel` task 0.55, `far_travel` task 0.00; pilot H6 failed). The
pre-registration kept that grid and its gates unchanged for fresh formal seeds
380150–380169.

## Decision

Add experiment/code 0226 with:

- Task contract `world.drone.formation-convoy.v1` unchanged from 0224
  (formation radius ≤11.0, corridor band ±20 every tick including reset,
  canonical collision radius 1.0).
- Seven fixed variants: `default` (lane 40–60, centers 24/76, radius 7–9),
  `low_lane` (20–30), `high_lane` (70–80), `wide_travel` (centers 18/82),
  `far_travel` (14/86), `small_formation` (radius 4.5–6.0),
  `large_formation` (9.2–10.2); base angles and limits unchanged.
- Train one shared 17-feature local-view BC/DAgger policy on default geometry
  exactly as 0225 (20 teacher + 2 × 20 DAgger episodes seeds
  31000/32000/33000; 64×64 MLP max_iter 300, sensor range 60, collision radius
  1).
- Evaluate independent PD, teacher, local BC, local DAgger on all variants over
  fresh formal seeds 380150–380169; replay local DAgger default seed 380150.
- Pre-registered H1–H10 splitting collision safety (H5) from formation/corridor
  constraint preservation (H6), plus non-travel generalization (H7); no task/
  world core changes, frozen `drone-v0.1` untouched, no benchmark freeze.

## Consequences

- Formal 0226: default 1.00 task/world / 0 collisions / 0 violations / min sep
  9.24; low_lane 0.90 / 0 / 0 / 8.58; high_lane 1.00 / 0 / 0 / 8.61;
  small_formation 1.00 / 0 / 0 / 5.60; large_formation 1.00 / 0 / 0 / 11.19.
  `wide_travel` task 0.50 (world 1.00, zero collisions, formation violations
  0.50, peak formation radius 12.53); `far_travel` task 0.00 (world 0.60, zero
  collisions, formation violations 1.00, peak formation radius 16.16, final
  distance 2.01).
- Teacher 1.00 / 0 collisions / 0 violations on every variant; independent PD
  0.00 / collisions 1.00 on every variant; local BC mean 0.0143, local DAgger
  mean 0.7714. H1–H5 and H7–H10 pass; **H6 fails**; `positive = false`.
- Replay exact: local DAgger default seed 380150, 469 actions, hash
  `5c5896235dfc9b479340b5e99b992ccbf877bd3e7f7e12cf5e480240f46455c6`.
- Training/eval 538.7 s; rows teacher 37,492 / DAgger 193,788; 7 variants × 20
  seeds × 4 policies.
- Lane/formation-radius shifts transfer cleanly, but travel-span extrapolation
  violates the formation-radius constraint despite collision safety; do not
  retune 0226 on formal seeds. Frozen `drone-v0.1` unchanged; no benchmark
  freeze.

## Alternatives

- **Lower H6 or add travel variants to training and rerun.** Rejected: would
  tune gates/training on test; report mixed result as-is.
- **Drop travel variants or change to rotated geometry.** Rejected: pilot
  showed rotated base angles let independent PD avoid collision via discrete
  timing and invalidated the task's collision discriminator; travel variants
  are valid task variants and expose the actual constraint failure.
- **Promote formation task to frozen `drone-v0.1`.** Rejected: frozen benchmark
  immutable; any promotion requires a future benchmark version.
