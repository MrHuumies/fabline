# ADR 0097 — Test shared local-view BC/DAgger on four-drone collision crossing

- **Status:** accepted; **mixed/negative** learned multi-drone baseline (0219:
  local DAgger 0.75 success / 0 collisions; 3 of 11 gates fail); no benchmark
  freeze
- **Date:** 2026-12-16
- **Related:** RFC 0050, ADR 0067, ADR 0096,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-collision-crossing.md), experiments 0218–0219

## Context

0218 validated the scripted four-drone canonical collision-crossing task, but
no learned multi-drone baseline existed. The two-drone local policy (0211)
hardcodes two drones, so the local-view learner needs a shared per-drone
observation over three other drones.

## Decision

Add experiment/code `0219` with shared local-view BC/DAgger on
`world.drone.collision-crossing.v1`:

- 17-feature per-drone observation: own state + target offset (8) plus
  relative position/visibility of the other three drones (9), sensor range 60,
  action predicted per drone from a shared MLP (2×64, max_iter 300).
- Train under canonical collision (`drone_collision_radius=1.0`): 20 teacher
  episodes + 2 DAgger rounds ×20 episodes; formal fresh seeds 220150–220169.
- Pre-registered 11 gates; no changes to world, task, collision radius, or
  default behavior; no benchmark freeze.

## Consequences

- Formal result is mixed/negative: local BC 0.15 success / 0.15 collisions /
  min sep 0.76 / score 1.5550; local DAgger 0.75 task/world success / 0.00
  collisions / min sep 5.96 / score 7.8423 / 655.4 steps; teacher 0.95 success
  / 0 collisions / min sep 7.79 / score 9.8477.
- Gates H3 (BC collisions 0.15 > 0.10), H4 (DAgger 0.75 < 0.80), and H7
  (7.8423 < 8.3705) fail; the other 8 pass. DAgger beats BC by +0.60 success
  and eliminates collisions.
- Teacher ceiling is 0.95 because seed 220162 ends with mean final distance
  1.1521 > target radius 1.0 without colliding after 1,500 steps; likely parked
  neighbors within avoid radius 35 push target-sitting drones slightly out.
- Replay exact: seed 220150, 1,500 actions, hash
  `50da09e759bb53334c397c5f1797fdfe36939db6361612c204fad39762b3f13c`.
- No gates lowered, no retuning on formal seeds; learned collision-crossing
  baseline line is closed at this budget unless a new pre-registration changes
  task/teacher or method.

## Alternatives

- **Raise DAgger rounds or tune architecture on formal seeds.** Rejected:
  would violate the pre-registration.
- **Lower the 0.80 success gate.** Rejected: report the mixed result.
- **Change task geometry/avoid radius to fix teacher settling.** Deferred to a
  separate pre-registration; 0219 made no task change.
- **Freeze a benchmark now.** Rejected: mixed learned result and no
  expected-summary surface.
