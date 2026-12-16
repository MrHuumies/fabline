# ADR 0104 — Add a four-drone corridor-swap canonical collision task

- **Status:** accepted; scripted multi-drone corridor task audit positive
  (0220); learned local baseline subsequently positive with robust settle-7
  teacher in ADR 0105 (0221); all gates pass; frozen `drone-v0.1` unchanged;
  no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0050, ADR 0067, ADR 0094, ADR 0096, ADR 0103,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-corridor-swap.md), experiments 0216–0219

## Context

0218 introduced a four-drone antipodal circular crossing, but its teacher had a
parked-neighbor settling artifact (mean final distance 1.1521 on one seed in
0219) and only one crossing geometry. The multi-drone collision area needed a
corridor/convoy geometry with a clean settle-aware teacher before testing a
learned baseline beyond the circular crossing.

## Decision

Add `world.drone.corridor-swap.v1` (experiment 0220) with:

- four drones on one seeded horizontal lane `y ~ U(40,60)` at ordered x
  ranges left-rear `8–16`, left-front `24–32`, right-front `68–76`, right-rear
  `84–92`; left/right pairs swap to opposite-side positions across the
  corridor;
- canonical `drone_collision_radius=1.0`, no task-layer separation check,
  1,500 max steps;
- independent PD, settle-aware all-pairs separation-aware PD (`kp=0.2`,
  `kd=0.5`, avoid radius 25, repulsion 4.0, side gain 4.0, settle radius 5.0),
  hover, per-seed random;
- formal fresh seeds 250150–250169; replay separation-aware seed 250150;
- no world-core changes, frozen `drone-v0.1` untouched, no learned baseline in
  this audit, no benchmark freeze.

## Consequences

- Formal 0220 on fresh seeds: independent PD collides 1.00 (task/world 0.00,
  min sep 0.003, 136.7 steps); separation-aware teacher succeeds 1.00 / 0
  collisions / min sep 7.62 / mean min sep 9.33 / 486.1 steps / score 10.4237;
  hover/random fail (random collisions 0.05); all seven gates pass.
- Replay exact: seed 250150, 447 actions, hash
  `174fe008bf408a24939b8de44e1ce588aa24d17f2c4ac3339086591188131b47`.
- Settle-aware teacher resolves the parked-neighbor artifact without altering
  canonical dynamics: within 5 of own target a drone stops applying mutual
  avoidance; moving drones still avoid it.
- Adds a second multi-drone canonical collision geometry (collinear corridor
  convoy swap) distinct from the antipodal circle crossing; learned baseline
  remains next.

## Alternatives

- **Modify 0218 circular crossing teacher/geometry.** Rejected: closed line
  and historical evidence preserved; add a new task instead.
- **Add learned baseline in the same slice.** Deferred to 0221; keep task
  audit scripted first.
- **Replace `drone-v0.1` task or freeze immediately.** Rejected: `drone-v0.1`
  is frozen and immutable; new task requires a future benchmark version.
