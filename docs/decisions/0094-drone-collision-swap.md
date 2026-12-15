# ADR 0094 — Add opt-in canonical drone–drone collision and collision-swap task

- **Status:** accepted; opt-in canonical collision mechanic + task audit
  positive (0216); default behavior unchanged; no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0046, RFC 0049, RFC 0050, ADR 0067, ADR 0085,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-collision-swap.md), experiment 0216

## Context

RFC 0049 opened task-layer pairwise separation and 0207 measured violations
without changing canonical dynamics. Future tasks need contact to be a
canonical outcome visible in state hashes/replays. RFC 0050 specifies opt-in
canonical drone–drone collision while preserving default `0.0` behavior.

## Decision

- Add `DroneConfig.drone_collision_radius: float = 0.0` validated non-negative.
- In `DroneWorld.step`, after movement/obstacle checks, when radius >0, alive
  pairs with center distance ≤ radius both become `alive=False`, velocity 0,
  non-negative battery, before success/done computation; no new state field.
- Add task `world.drone.collision-swap.v1` using crossing-swap geometry with
  canonical collision radius 1.0 (no task-layer separation check), scripted
  policies, replay, and core unit tests.
- No changes to frozen factory benchmarks, default drone behavior, or
  learned baselines; no benchmark freeze.

## Consequences

- Core tests: negative radius rejected; default 0.0 keeps overlapping drones
  alive; radius 2.0 marks overlapping pair dead and done.
- 0216: independent PD collision rate 1.00, task 0.00, world 0.00, min sep
  0.18, 124.0 steps; separation-aware PD task 1.00 / world 1.00 / collisions
  0.00 / min sep 9.94 / 10.4491 score / 291.3 steps; hover/random success 0.00.
- All seven gates pass; replay exact (seed 110150, 284 actions, hash
  `12089513d3b049e4ebdf9c05e0e4b69e54bc5e0be1c0043283d24220203d40df`).
- Default task behavior and hashes are unchanged; canonical collision is
  opt-in and available to future formation/corridor tasks.
- No learned collision baseline; no benchmark freeze.

## Alternatives

- **Collision always on.** Rejected: changes existing task outcomes and hashes.
- **Keep task-layer separation only.** Rejected: task-layer checks do not
  alter canonical state; collision needs canonical death/failure.
- **Add new collision state fields/events.** Rejected for this slice:
  `DroneBody.alive` already captures death deterministically.
- **Freeze a benchmark now.** Rejected: one scripted task audit, no learned
  baseline/expected-summary surface.
