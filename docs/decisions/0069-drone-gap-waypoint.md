# ADR 0069 — Add the offset-gap drone task

- **Status:** accepted; experimental task-layer layout; no benchmark freeze
- **Date:** 2026-12-04
- **Related:** RFC 0046, ADR 0067, ADR 0068,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-gap-waypoint.md), experiment 0170
- **Predecessor:** the single blocked-waypoint task (0168) is valid but BC
  saturates (0169); a more spatial layout is needed.

## Context

The single blocking obstacle is a clean sensing diagnostic, but its learned
baseline is saturated. A wall with an offset gap adds route-finding: the drone
must find an opening below the target line, pass through it, and climb back to
the target. Target-only control should fail more often than on the single-block
layout.

## Decision

Add `world.drone.gap-waypoint.v1` as an experimental **task-layer** layout:

- one vertical wall at x=50 built from overlapping circular obstacles;
- gap center 40, width 12;
- seeded start on the left, fixed target on the right;
- 16-ray local observation, 20-unit range;
- local potential controller with target attraction and ray repulsion;
- canonical `DroneState` carries the wall obstacles; task config and replay
  metadata carry the layout.

The world step function and factory ladder do not change. The task is not frozen
and has no expected-summary/runner surface.

## Consequences

- 0170 gives a harder spatial diagnostic: local 1.00 / 10.3715 / 425.6 vs PD
  0.15 / 1.6105; local collisions 0.00, PD collisions 0.85.
- Full-data BC saturates (1.00 / 10.3715). With five teacher episodes, BC is
  0.60 and two DAgger rounds ×5 recover 1.00 (0171); limited-data BC is
  unstable, not a scaling law. An observation limit is the next challenge.
- Replay needs the seed, action log, and gap layout config.
- The layout is fixed content, not a general obstacle-course benchmark.
- A benchmark freeze, renderer, or multi-layout suite requires a separate
  decision.

## Alternatives

- **Keep the single block.** Rejected as sufficient: it is already saturated for
  BC and less spatial.
- **Use a centered gap.** Rejected: target-only PD still found it too easily in
  the pilot.
- **Use an offset gap with a local search policy.** Adopted; it separates PD
  from local sensing while staying scripted-solvable.
- **Promote the BC pilot.** Rejected: BC/DAgger saturate, so it adds no
  discrimination.
- **Freeze a drone benchmark now.** Rejected: no observation-limited challenge,
  no multi-layout suite, and no expected-summary/runner surface.
