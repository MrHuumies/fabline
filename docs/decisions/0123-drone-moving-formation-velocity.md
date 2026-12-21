# ADR 0123 — Test velocity-aware observation for moving-formation extrapolation

- **Status:** accepted; **negative feature-gain result / mixed extrapolation**
  (0239; 8 of 10 gates pass; velocity-aware 19-feature DAgger and 17-feature
  local DAgger both average 0.6125 on unseen velocity extrapolation; H7/H8
  fail; no retuning; frozen `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-21
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0118,
  ADR 0115–0123, [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0225,
  0231–0239

## Context

0234 showed that geometry/target-velocity coverage DAgger with the shared
17-feature local view reaches 1.00 on all 11 training variants and four
held-out combos. A remaining representation question was whether explicitly
adding canonical mean target-velocity channels (19-feature velocity-aware view)
improves extrapolation to unseen target velocities beyond the coverage training
range, compared with the existing 17-feature view under the same budget.

A disclosed pilot on validation seeds 640150–640169 trained both views on the
same 11 training variants (66 teacher + 2 × 66 DAgger episodes). Both reached
1.00 on default and very slow targets, but extrapolation failed: local mean
0.6625 vs velocity 0.6000; H7/H8 failed. The formal pre-registration kept the
design/gates and fixed fresh seeds 650150–650169.

## Decision

Add experiment/code 0239 with:

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232.
- Local condition: existing 17-feature `local_observation`.
- Velocity-aware condition: 19 features, appending canonical mean target
  `vx/vy` divided by `thrust_max`; no canonical state/hash change.
- Both conditions: 66 teacher + 2 × 66 DAgger episodes cycling the 11 0233
  training variants (6/variant/round), seeds 31000/32000/33000; shared 64×64
  MLP max_iter 300, sensor range 60.
- Evaluate independent PD, teacher, local BC/DAgger, velocity BC/DAgger on
  default + four unseen-velocity extrapolation variants (`(0.15,0)`, `(1.5,0)`,
  `(0,0.4)`, `(-1.2,0)`) over fresh seeds 650150–650169; replay velocity
  DAgger default seed 650150.
- Pre-registered H1–H10 (teacher/independent, default works, BC weak, velocity
  extrapolation, velocity-over-local extrapolation, replay/hash, cost); no
  task/world core changes, frozen `drone-v0.1` untouched, no benchmark freeze.

## Consequences

- Formal 0239: local and velocity DAgger both 1.00 task/world / 0 collisions /
  0 violations on default and `(0.15,0)`. On `(1.5,0)`: local 0.35 (0.10
  collisions, 0.65 formation violations, peak 36.21) vs velocity 0.60 (0.40
  collisions, 0.35 formation violations, peak 32.14). On `(0,0.4)`: local 1.00
  vs velocity 0.85 (formation/corridor violations 0.15, peak 15.56). On
  `(-1.2,0)`: local 0.10 (collisions 0.90, violations 0.55) vs velocity 0.00
  (collisions 1.00, violations 0.65). Extrapolation means both 0.6125.
- Local BC and velocity BC 0.00 on all five variants; teacher 1.00 / 0 / 0 on
  all five; independent PD 0.00 / collisions 1.00 all.
- H1–H6, H9, H10 pass; **H7 velocity extrapolation and H8 velocity-over-local
  extrapolation fail**; `positive = false`.
- Replay exact: velocity DAgger default seed 650150, 372 actions, hash
  `417903b4494970ef6c5631d57be3bc681fc4267827bf34a82b4b7f5e998ad017`.
- Training/eval 732.8 s; rows local teacher 98,844 / DAgger 442,260; velocity
  teacher 98,844 / DAgger 575,168; 20 seeds × 5 variants.
- Velocity-aware channels do not improve unseen-velocity extrapolation at this
  coverage budget; both views fail far extrapolation safety/constraints. Do
  not retune 0239. Frozen `drone-v0.1` unchanged; no benchmark freeze.

## Alternatives

- **Drop extrapolation variants or lower H7/H8.** Rejected: would tune on
  test; report negative feature result as-is.
- **Increase training/episode budget or add extrapolation curriculum.**
  Deferred to a new pre-registration on fresh seeds.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
