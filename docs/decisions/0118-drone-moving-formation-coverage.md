# ADR 0118 — Test geometry and target-velocity coverage DAgger for moving formation

- **Status:** accepted; **positive coverage recovery + held-out transfer**
  (0234; all 13 gates pass; coverage DAgger 1.00 on 14/15 variants and 0.95 on
  `large_formation`, zero collisions; mean coverage 0.9967 vs control 0.4733
  and coverage BC 0.0233; all four held-out variants 1.00; no retuning; frozen
  `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-20
- **Related:** RFC 0046, RFC 0048, RFC 0050, ADR 0067, ADR 0115–0117,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0225–0227,
  0231–0234

## Context

0233 tested the default-trained 17-feature local DAgger moving-formation policy
across eleven geometry and target-velocity variants and found mixed/negative
robustness: default, small formation, and slow target transferred at 1.00, but
lane shifts collided, travel shifts failed collisions/formation constraints,
large formation and fast target collided/violated, reverse target timed out,
and vertical target violated the corridor constraint (H5–H8 fail, 7/11 gates).
The natural follow-up was a coverage DAgger curriculum over all eleven training
variants, with held-out combinations to test transfer rather than only fitting
training variants.

A disclosed pilot on validation seeds 540150–540169 used all eleven 0233
variants for coverage training and four held-out variants (`heldout_mid_lane`,
`heldout_medium_target`, `heldout_diagonal_target`, `heldout_low_lane_slow`).
Coverage DAgger reached 1.00 on all 15 variants with zero collisions/violations;
control mean was 0.47 and coverage BC 0.03. The pre-registration kept the
design/gates and fixed fresh formal seeds 550150–550169.

## Decision

Add experiment/code 0234 with:

- Task contract `world.drone.moving-formation.v1` unchanged from 0231/0232
  (RFC 0048 target velocities, formation radius `<=11.0`, corridor band ±20,
  canonical collision radius 1.0).
- Control: default-only 20 teacher + 2 × 20 DAgger episodes seeds
  31000/32000/33000 (same 17-feature local view, sensor range 60, shared
  64×64 MLP max_iter 300).
- Coverage: 66 teacher + 2 × 66 DAgger episodes cycling across the 11 0233
  training variants (6 episodes/variant/round), same architecture/features/seed
  blocks; held-out variants excluded from training.
- Four held-out variants: `heldout_mid_lane` lane 30–40;
  `heldout_medium_target` velocity `(0.8,0)`; `heldout_diagonal_target`
  `(0.6,0.3)`; `heldout_low_lane_slow` lane 20–30 + `(0.3,0)`.
- Evaluate independent PD, moving teacher, control DAgger, coverage BC, and
  coverage DAgger on all 15 variants over fresh seeds 550150–550169; replay
  coverage DAgger default seed 550150.
- Pre-registered H1–H13 (teacher robust, independent fails, default preserved,
  seen travel/lane-formation/velocity recovered, held-out transfer, collision
  safety, constraints preserved, coverage improves failures, coverage over BC,
  replay/hash, cost); no world/task core changes, frozen `drone-v0.1` untouched,
  no benchmark freeze.

## Consequences

- Formal 0234: coverage DAgger reaches 1.00 task/world success / 0 collisions
  / 0 violations on 14 of 15 variants; `large_formation` is 0.95 task / world
  1.00 / 0 collisions / 0.05 formation violations / peak 11.007 / min sep 11.87
  / score 10.2661. Min separation ≥5.80 across all variants.
- All four held-out variants reach 1.00 with zero collisions/violations:
  `heldout_mid_lane`, `heldout_medium_target`, `heldout_diagonal_target`,
  `heldout_low_lane_slow`.
- Summary: coverage mean 0.9967 vs control 0.4733 vs coverage BC 0.0233; on the
  eight 0233-failing variants coverage mean 0.99375 vs control 0.21875 (+0.775).
  Teacher 1.00 / 0 collisions / 0 violations all 15 variants; independent PD
  0.00 / collisions 1.00 all. All thirteen gates pass.
- Replay exact: coverage DAgger default seed 550150, 375 actions, hash
  `b2e1918d79469e2aeae774acc751b3710a2e5d43279ec6deab2e39dd98d5caa5`.
- Training/eval 893.4 s; rows control teacher 30,000 / final DAgger 176,500;
  coverage teacher 98,844 / final DAgger 442,260; 11 training + 4 held-out
  variants × 20 seeds × 5 policies.
- Geometry/target-velocity coverage closes the 0233 failures and transfers to
  interpolated/combination/diagonal held-out variants; BC remains insufficient;
  scope is the 0233 geometry/velocity family plus four held-out variants, not
  arbitrary mechanics or observation-noise/delay robustness.

## Alternatives

- **Add variants to 0233 or retune its gates.** Rejected: 0233 is closed
  historical evidence; use a new pre-registered coverage experiment.
- **Include held-out variants in training.** Rejected: would remove the
  transfer test; held-out variants stayed excluded.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable;
  any promotion requires a future benchmark version.
