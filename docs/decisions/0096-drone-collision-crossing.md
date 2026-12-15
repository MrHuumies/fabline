# ADR 0096 — Add a four-drone canonical collision crossing task

- **Status:** accepted; scripted multi-drone canonical collision task audit
  positive (0218); all gates pass; default behavior unchanged; no benchmark
  freeze
- **Date:** 2026-12-16
- **Related:** RFC 0050, ADR 0067, ADR 0094, ADR 0095,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-collision-crossing.md), experiments 0216–0218

## Context

RFC 0050 defined opt-in canonical pair collision for all alive drone pairs, and
0216/0217 audited only two drones on a head-on swap and its collision-radius
margin. The core all-pairs collision loop and multi-drone avoidance were
untested at n_drones > 2.

## Decision

Add task `world.drone.collision-crossing.v1` with scripted baselines, replay,
and tests:

- four drones on a seeded circle around `center ~ U(45,55)^2`, spawn radius
  `~ U(22,28)`, base angle in `{0, π/4, π/2, 3π/4}`, targets antipodal;
- canonical `drone_collision_radius=1.0`, no task-layer separation check,
  1,500 max steps;
- policies: independent PD, all-pairs separation-aware PD (`kp=0.2`,
  `kd=0.5`, avoid radius 35, repulsion 3.0, side gain 4.0), hover, random;
- formal fresh seeds 200150–200169; replay separation-aware seed 200150;
- no core mechanic changes, no learned multi-drone baseline, no benchmark
  freeze.

## Consequences

- Formal 0218: independent collision rate 1.00, task/world success 0.00, min
  separation 0.31, mean steps 99.5; separation-aware task/world success 1.00,
  0.00 collisions, min separation 7.81, mean steps 342.9, score 10.3433; hover
  and random 0.00 task success (random collisions 0.05); all seven gates pass.
- Replay exact: seed 200150, 322 actions, hash
  `4adc33088274f1bfef97f530fce8e606980bd91cf7bba8108979c2bd36ec7ec4`.
- Confirms canonical all-pairs collision and all-pairs avoidance for four
  drones; default world behavior and two-drone collision-swap task unchanged.
- Scripted only; no learned multi-drone policy, formation physics, or benchmark
  freeze.

## Alternatives

- **Extend the two-drone policy parameters to four drones.** Rejected: the
  0207 gap/repulsion/side settings stall symmetric four-way crossings; the
  task's all-pairs policy needs different gains, disclosed in pre-registration.
- **Add formation physics or n > 4 tasks.** Deferred; no current evidence that
  more geometry is needed before a learned multi-drone baseline.
- **Freeze a benchmark now.** Rejected: one scripted task audit with no
  expected-summary surface.
