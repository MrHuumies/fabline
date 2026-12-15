# ADR 0085 — Add a task-layer crossing-swap separation task

- **Status:** accepted; task-layer separation task audit positive (0207); no
  canonical collision physics; no benchmark freeze
- **Date:** 2026-12-15
- **Related:** RFC 0049, RFC 0046, ADR 0067,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-crossing-swap.md), experiment 0207

## Context

World #2 has deterministic two-drone search and report tasks, but no task
exercises mutual separation or passing coordination. The reporter tasks keep
drones spatially separated, and the canonical world has no collision or
formation mechanic. A task-layer separation constraint can open the
coordination axis without changing canonical world dynamics.

## Decision

Add `world.drone.crossing-swap.v1` per RFC 0049:

- two drones head-on on a seeded horizontal lane start at opposite ends and
  target each other's start positions;
- canonical `DroneWorld`, `DroneState`, and step are unchanged;
- task-layer pairwise separation minimum 8.0 checked every tick including
  reset; task success = world success and no separation violation;
- scripted baselines: independent PD, separation-aware PD (radial repulsion
  plus right-hand passing side force), hover, random;
- deterministic replay of the separation-aware policy.

## Consequences

- 0207 task audit (20 seeds): separation-aware task success 1.00, violations
  0.00, min separation 9.94, mean min separation 11.20, mean steps 291.3;
  independent world success 1.00 but violations 1.00, task success 0.00, min
  separation 0.005, mean 0.20; hover/random task and world success 0.00.
- All ten gates pass; replay exact (seed 110150, 284 actions, hash
  `12089513d3b049e4ebdf9c05e0e4b69e54bc5e0be1c0043283d24220203d40df`).
- The task-layer check is a real discriminator even though both crossing
  policies have world score ~10.45.
- Separation-aware passing costs +52 mean steps vs independent.
- No learned separation baseline; no canonical collision/damage/formation
  physics; one lane, one threshold, two drones.
- No benchmark freeze.

## Alternatives

- **Add canonical drone-drone collision/damage to the world.** Deferred:
  changes canonical state/step semantics and needs a separate RFC/ADR and
  test plan.
- **Add a learned baseline immediately.** Deferred: scripted task audit is
  the prerequisite; learned policy is the next slice.
- **Use randomized starts instead of exact swap.** Rejected for this slice:
  exact swap guarantees a head-on separation test; seed variation comes from
  lane y/x ranges and parity.
- **Freeze a benchmark now.** Rejected: one lane/threshold, no learned
  baseline, no expected-summary/runner surface.
