# ADR 0124 — Test extrapolation-velocity coverage DAgger for moving formation

- **Status:** accepted; **positive** (0240; all 12 gates pass; coverage DAgger
  1.00 task/world success / 0 collisions / 0 violations on all 9 evaluated
  variants including all four extrapolation-train and all four held-out
  velocities; coverage extrapolation mean 1.00 vs control 0.6625; coverage BC
  mean 0.0333; no retuning; frozen `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-22
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0118,
  ADR 0115–0123, [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0225,
  0231–0240

## Context

0239 showed that adding velocity-aware observation channels did not improve
unseen-velocity extrapolation at the 11-variant coverage budget: both 17-feature
local and 19-feature velocity-aware DAgger averaged 0.6125 on four unseen
velocities, failing far fast/vertical/reverse safety and H7/H8. A separate
open question was whether expanding the shared 17-feature local-view training
coverage with those four extrapolation velocities recovers far-velocity control
and transfers to fresh held-out velocities beyond both sets.

A disclosed pilot on validation seeds 660150–660169 trained control (11 0233
variants, 66 teacher + 2 × 66 DAgger episodes) and coverage (11 base + four
extrapolation velocities = 15 variants, 75 teacher + 2 × 75 DAgger episodes).
Coverage reached 1.00 task/world / 0 collisions / 0 violations on all nine
evaluated variants; control extrapolation mean was 0.6125; all 12 pilot gates
passed. The formal pre-registration kept the design/gates and fixed fresh
seeds 670150–670169.

## Decision

Add experiment/code 0240 with:

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232.
- Shared 17-feature `local_observation`; no canonical state/feature change.
- Control: 66 teacher + 2 × 66 DAgger episodes cycling 11 0233 variants
  (6/variant/round), seeds 31000/32000/33000.
- Coverage: 75 teacher + 2 × 75 DAgger episodes cycling 15 variants (11 base +
  four extrapolation velocities `(0.15,0)`, `(1.5,0)`, `(0,0.4)`, `(-1.2,0)`;
  5/variant/round), seeds 31000/32000/33000.
- Both: shared 64×64 MLP max_iter 300, sensor range 60, 2 DAgger rounds.
- Evaluate independent PD, teacher, control DAgger, coverage BC, coverage
  DAgger on default + four `extrap_train` + four fresh `heldout` velocities
  (`(0.2,0)`, `(1.6,0)`, `(0,0.45)`, `(-1.4,0)`) over fresh seeds
  670150–670169; replay coverage DAgger default seed 670150.
- Pre-registered H1–H12 (teacher/independent, default control/coverage works,
  extrapolation recovery, held-out transfer, collision safety, constraints,
  coverage-over-control extrapolation gain, coverage-over-BC, replay/hash,
  cost); no task/world core changes, frozen `drone-v0.1` untouched, no
  benchmark freeze.

## Consequences

- Formal 0240: coverage DAgger is 1.00 task/world / 0 collisions / 0
  formation+corridor violations on all nine variants (default, four
  extrapolation-train, four held-out); min sep 6.94–9.94, peak formation radius
  9.98–10.57, score 10.2611–10.2623.
- Control is 1.00 on default/very-slow/vertical-high but 0.65 on fast
  (0.25 formation violations, peak 13.05) and 0.00 on reverse-fast (1.00
  collisions, 0.45 formation violations, peak 15.27); extrapolation mean
  0.6625 vs coverage 1.00 (+0.3375). Held-out control: slow-mid 0.95, fast
  0.55 (0.30 collisions, 0.45 formation/0.30 corridor violations, peak 36.99),
  vertical 0.85 (0.15 corridor violations), reverse 0.00 (1.00 collisions,
  0.45 formation violations, peak 23.52); coverage 1.00 all four.
- Coverage BC mean 0.0333; teacher 1.00 / 0 / 0 all nine; independent PD
  0.00 / collisions 1.00 all.
- All 12 gates pass; `positive = true`. Replay exact: coverage DAgger default
  seed 670150, 379 actions, hash
  `197b638aca15d04b55e2753d3cca076cf9b7324c0827dfbdd7f70f1435460ff8`.
- Training/eval 649.4 s; rows control teacher 98,844 / DAgger 442,260; coverage
  teacher 112,264 / DAgger 481,328; 20 seeds × 9 variants.
- Extrapolation-velocity coverage recovers far-velocity control and transfers
  to held-out velocities safely at this budget; BC remains insufficient. Do not
  retune 0240. Frozen `drone-v0.1` unchanged; no benchmark freeze.

## Alternatives

- **Keep velocity-aware features from 0239.** Rejected: 0239 was negative for
  the feature gain; coverage with the existing local view passes cleanly.
- **Reduce variant exposure or skip held-out velocities.** Rejected: the
  pre-registered 75-episode coverage budget keeps 5/variant/round and fresh
  held-out velocities test genuine transfer.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
