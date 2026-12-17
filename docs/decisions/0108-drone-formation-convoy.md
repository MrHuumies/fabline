# ADR 0108 — Add a four-drone formation-convoy corridor task

- **Status:** accepted; positive scripted formation-convoy corridor task audit
  (0224; all 9 gates pass); task-layer formation/corridor constraints with
  canonical collision; no learned baseline yet; frozen `drone-v0.1` untouched;
  no benchmark freeze
- **Date:** 2026-12-17
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0103, ADR 0104–0107,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-formation-convoy.md), experiments 0216–0224

## Context

The four-drone corridor collision line (0220–0223) mapped swap task, local
DAgger baseline, geometry robustness, and coverage training, leaving formation
behavior open in world #2. RFC 0046 lists multi-agent formation as planned
coverage, and the earlier collision tasks were all point-to-point crossing or
swap geometries without a formation constraint. A new task-layer formation
convoy corridor task can test coordinated formation tracking under opt-in
canonical collision without adding new canonical state or physics.

## Decision

Add `world.drone.formation-convoy.v1` (experiment 0224):

- four drones at a seeded diamond/cross formation around `(24, lane_y)`, lane
  center `y ~ U(40,60)`, formation radius `U(7,9)`, base angle in
  `{0, π/4}`; targets are antipodal slots around `(76, lane_y)`;
- canonical `drone_collision_radius=1.0`, 1,500 max steps, target radius 1.0;
  no new canonical state; default world behavior unchanged;
- task-layer constraints checked every tick including reset: formation radius
  `<=11.0` (max distance to centroid) and corridor band `|y - lane_y|<=20.0`;
  task success = world success and no formation/corridor violation;
- policies: independent PD, generic separation-aware PD, slot-tracking
  formation teacher (`FormationConvoyPD`, 420-step smoothstep rotation and
  translation), hover, per-seed random;
- formal fresh seeds 340150–340169; validation pilot 330150–330169 and
  stability 335150–335169; replay formation teacher seed 340150;
- no learned baseline in this task audit; frozen `drone-v0.1` untouched; no
  benchmark freeze.

## Consequences

- Formal 0224: formation teacher 1.00 task/world success / 0.00 collisions /
  0.00 formation violations / 0.00 corridor violations / min sep 9.43 / peak
  formation radius 8.85 (limit 11.0) / 468.8 steps / score 10.3714; independent
  PD 0.00 task/world / collisions 1.00 (min sep 0.32, peak formation radius
  17.27); separation-aware avoidance 0.25 world success but 0.00 task success
  (collisions 0.20, violations 1.00, peak formation radius 22.49); hover/random
  0.00 task success. All nine gates pass.
- Replay exact: seed 340150, 470 actions, hash
  `25c473f2ef062a16312c6f39d59a031f3544c7976a867fa91e73870265c910df`.
- The formation/corridor constraints discriminate a formation-tracking teacher
  from generic avoidance, while canonical collision discriminates independent
  PD; hover/random fail.
- Adds a new multi-agent formation axis distinct from corridor swap/crossing;
  learned baseline remains next; no benchmark freeze.
- Frozen `drone-v0.1` is unchanged; default drone world/collision behavior is
  unchanged.

## Alternatives

- **Add canonical formation physics or new state fields.** Rejected: task-layer
  formation metric is sufficient for this diagnostic; no new mechanic needed.
- **Add a learned baseline in the same slice.** Deferred; keep scripted task
  audit separate first. A future baseline should use shared progress/phase or
  formation-slot features.
- **Promote into frozen `drone-v0.1`.** Rejected: frozen benchmark immutable;
  any promotion requires a future benchmark version.
