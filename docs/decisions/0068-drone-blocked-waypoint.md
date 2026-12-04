# ADR 0068 — Add the blocked-waypoint drone task

- **Status:** accepted; experimental task-layer layout; no benchmark freeze
- **Date:** 2026-12-04
- **Related:** RFC 0046, ADR 0067, [world card](../worlds/drone.md),
  [task card](../tasks/drone-blocked-waypoint.md), experiment 0168
- **Predecessor:** the local range/obstacle scaffold (0167) passes its gates but
  is not sensing-dependent; target-only PD remains stronger.

## Context

The 0167 local task uses sparse random obstacles. It is a valid local-sensor
scaffold, but target-only PD reaches 0.85 while local potential reaches 0.70, so
it does not show that local sensing is necessary. World #2 needs a layout where
the direct route is blocked and a blind controller fails.

A wall-with-a-gap pilot still let target-only PD through too often (0.65–0.70
success). A single large circular obstacle centered on the route separated
cleanly in the pilot: local 1.00 vs target-only PD 0.05.

## Decision

Add `world.drone.blocked-waypoint.v1` as an experimental **task-layer** layout:

- one circular obstacle at (50, 50), radius 10;
- seeded start on the left, fixed target on the right;
- 16-ray local observation, 20-unit range;
- local potential controller with target attraction and ray repulsion;
- canonical `DroneState` carries the obstacle; the task config and replay
  metadata carry the layout.

The world step function and factory ladder do not change. The task is not frozen
and has no expected-summary/runner surface.

## Consequences

- 0168 gives a clean sensing-dependent diagnostic: local 1.00 success / 10.4665
  vs PD 0.05 / 0.7047; local collisions are 0.00, PD collisions 0.95.
- Follow-up BC/DAgger (0169) matches the teacher at 1.00 / 10.4665 but adds no
  gain; BC already saturates. A harder layout is the next method step.
- Replay needs the seed, action log, and layout config, not the seed and actions
  alone.
- The layout is fixed content, not a general obstacle-course benchmark.
- A benchmark freeze, renderer, or multi-layout suite requires a separate
  decision.

## Alternatives

- **Keep 0167 as the local task.** Rejected: target-only PD is stronger, so it
  does not test sensing.
- **Use a wall with a gap.** Deferred: the pilot separation was too weak.
- **Use dense random obstacles.** Deferred: dense fields made local potential
  worse without reliably breaking PD.
- **Train a learned policy first.** Rejected: the task should separate scripted
  target-only from scripted local control first.
- **Freeze a drone benchmark now.** Rejected: no learned local baseline, no
  multi-layout suite, and no expected-summary/runner surface.
