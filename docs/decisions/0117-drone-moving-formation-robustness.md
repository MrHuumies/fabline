# ADR 0117 — Test geometry and target-velocity robustness of moving-formation local policy

- **Status:** accepted; **mixed/negative robustness audit** (0233; H5–H8 fail,
  7 of 11 gates pass; local DAgger 1.00 on default/small-formation/slow-target
  but degrades on lane, travel, large-formation, and fast/reverse/vertical
  target shifts; no retuning; no benchmark freeze; frozen `drone-v0.1`
  untouched)
- **Date:** 2026-12-20
- **Related:** RFC 0046, RFC 0048, RFC 0050, ADR 0067, ADR 0115, ADR 0116,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0225–0226,
  0231–0232

## Context

0231 introduced `world.drone.moving-formation.v1` and validated a scripted
moving-slot formation teacher; 0232 showed a shared 17-feature local-view
BC/DAgger policy matches the teacher on default geometry/target velocity
`(0.6,0)` (1.00 success / 0 collisions / 0 violations), with a neutral
phase-aware ablation. It did not show how that policy behaves when the corridor
lane, travel span, formation radius, target speed, or target direction change.
0226 had shown that the static formation-convoy local policy failed travel-span
formation constraints, so robustness of the moving variant was the natural open
question.

A disclosed pilot on validation seeds 520150–520169 evaluated one default
local DAgger policy across eleven variants. It preserved default, small
formation, and slow target at 1.00 but degraded on lane shifts, travel shifts,
large formation, fast/reverse/vertical target velocities, with collisions or
violations; pilot gates H5–H8 failed. The formal pre-registration fixed fresh
seeds 530150–530169, the same eleven variants, and unchanged gates.

## Decision

Add experiment/code 0233 with:

- Task contract `world.drone.moving-formation.v1` unchanged from 0231/0232
  (RFC 0048 target velocities, task-layer formation radius `<=11.0`, corridor
  band `±20`, canonical collision radius 1.0).
- One shared 17-feature local-view BC/DAgger policy trained on default geometry
  exactly as 0232 primary: 20 teacher episodes seeds 31000–31019 + 2 × 20
  DAgger episodes seeds 32000–32019 / 33000–33019; shared 64×64 MLP
  (StandardScaler, max_iter 300, random_state 0), sensor range 60.
- Eleven fixed variants: `default`, `low_lane`, `high_lane`, `wide_travel`,
  `far_travel`, `small_formation`, `large_formation`, `slow_target`,
  `fast_target`, `reverse_target`, `vertical_target` (all same max steps 1500,
  rotation steps 420, corridor ±20, formation-radius max 11).
- Pre-registered H1–H11; evaluate independent PD, moving teacher, local BC,
  and local DAgger on fresh seeds `530150–530169`; replay default local DAgger
  seed 530150.
- No world/canonical collision changes; frozen `drone-v0.1` untouched; no
  benchmark freeze.

## Consequences

- Formal 0233: teacher 1.00 task/world success with 0 collisions/violations on
  all eleven variants; independent PD 0.00 / collisions 1.00 on all; mean local
  BC 0.0000; mean local DAgger 0.4091.
- Local DAgger preserves default (1.00 / 0 / 0 / min sep 9.68 / score 10.2619
  / 377.1 steps), small formation (1.00 / 0 / 0 / min sep 4.76 / peak 6.98 /
  score 10.2551), and slow target `(0.3,0)` (1.00 / 0 / 0 / min sep 9.23 /
  score 10.2626 / 949.3 steps).
- Local DAgger degrades elsewhere: `low_lane` 0.15 success / 0.85 collisions;
  `high_lane` 0.70 / 0.30 collisions; `wide_travel` 0.00 task / world 0.15 /
  0.85 collisions / 1.00 formation violations / peak 16.28; `far_travel` 0.00
  / 1.00 collisions / 1.00 formation violations / peak 22.94;
  `large_formation` 0.65 / 0.35 collisions / 0.15 formation violations / peak
  11.47; `fast_target` 0.00 / 1.00 collisions / 0.40 formation violations /
  peak 21.78; `reverse_target` 0.00 timeout with no collisions/violations;
  `vertical_target` 0.00 with 1.00 corridor violations (no collisions).
- H5 collision safety, H6 constraints, H7 non-travel geometry generalization,
  and H8 target-velocity generalization fail; H1–H4, H9–H11 pass (7/11 gates;
  `positive = false`).
- Replay exact: local DAgger default seed 530150, 378 actions, hash
  `c021af558019d92d89d4445bf2c409d6fba0719d87ca2b05cc8d6daee01992f2`.
- Training/eval 642.2 s; rows teacher 30,000 / DAgger 176,500; 20 eval seeds ×
  11 variants × 4 policies.
- The moving-formation local policy is valid in-distribution but not robust to
  geometry/target-velocity shifts at this representation/budget; the teacher
  remains solvable on all variants. Future coverage training or
  velocity-aware observation/feedforward requires a fresh pre-registration; do
  not retune 0233 on formal seeds.

## Alternatives

- **Retune features/budget on pilot or formal results.** Rejected: closed
  robustness diagnosis; any coverage/velocity-aware method is a new
  pre-registration.
- **Drop failing variants/gates.** Rejected: pre-registered robustness grid and
  gates are reported honestly.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable;
  any promotion requires a future benchmark version.
