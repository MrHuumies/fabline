# ADR 0095 — Sweep canonical collision radii on the collision-swap task

- **Status:** accepted; positive collision-radius margin diagnostic; all gates
  pass (0217); no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0050, ADR 0067, ADR 0094,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-collision-swap.md), experiments 0207–0217

## Context

0216 added opt-in canonical drone–drone collision (`drone_collision_radius`) and
audited radius 1.0. The clearance margin above radius 1 and the radius at which
teacher/learned policies start colliding were unmapped.

## Decision

Add a collision-radius sweep on `world.drone.collision-swap.v1`:

- radii `(0.25, 0.5, 1, 2, 5, 8, 10, 12)`; base radius 1.0; high marker 12.0;
- train local BC/DAgger as 0215 (local 11-feature view, sensor range 60,
  20 teacher + 2 × 20 DAgger episodes, seeds 31000 / 32000 / 33000);
- evaluate independent, teacher, local BC, local DAgger once per seed for
  min separation and world success; task success/collision recomputed for each
  radius from cached outcomes;
- fresh seeds 170150–170169; replay local DAgger at radius 1 seed 170150;
- no change to default world behavior, no learned collision-specific policy,
  no benchmark freeze.

## Consequences

- Margins: teacher min sep 9.93, local DAgger 9.74, local BC 1.70, independent
  0.05–0.44.
- Independent collides 1.00 for radii ≥0.5 (0.65 at 0.25).
- Teacher/local DAgger: 1.00/0.90 success, 0 collisions through radius 8;
  0.95/0.80 success at 10 (0.05/0.10 collisions); 0.10/0.00 at 12
  (0.90/0.90 collisions).
- Local BC world success 0.75 with collisions 0.20–0.25 at radii 2–10.
- All nine gates pass; 37.3 s; replay exact (radius 1.0, seed 170150, 291
  actions, hash
  `793df4362c5b45cc86c5d5810341a2a087fd25746901c9dd2056fb66763da615`).
- Canonical collision coverage now includes mechanic, task audit, and radius
  margin; no benchmark freeze.

## Alternatives

- **Raise collision_radius to 10 or 12.** Rejected for current tasks: radius 1
  has wide margin; radius 12 breaks both policies.
- **Rerun full rollouts per radius.** Unnecessary: task success/collision are
  deterministic functions of cached min separation and world success.
- **Add collision-specific learned policy.** Deferred to a follow-up.
- **Freeze a benchmark now.** Rejected: diagnostic only, no expected-summary
  surface.
