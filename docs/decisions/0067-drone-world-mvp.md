# ADR 0067 — Accept the 2D drone world MVP

- **Status:** accepted; MVP deterministic core implemented; no benchmark freeze
- **Date:** 2026-12-04
- **Related:** RFC 0046, [world card](../worlds/drone.md),
  [coverage map](../coverage-map.md), ADR 0066
- **Predecessor:** `factory-v0.19` remains the current benchmark; the factory
  method line is closed as diagnostic

## Context

The factory line cannot generate continuous physics, egocentric sensor streams,
actuator/sensor failure, or natural multi-agent formation data. Those are data
gaps, not more factory content. A minimal 2D drone world can generate them while
reusing FABLINE's contracts.

## Decision

Accept `drone` as an isolated world #2 MVP:

- 2D point-mass drones, continuous thrust, drag, wind, battery, circular
  obstacles, waypoint targets;
- deterministic fixed-step core, no global RNG, canonical state hash;
- `DroneReplay` seed + action log + metadata;
- pure `render_state()` for later visual replay/human recording;
- no benchmark freeze and no change to the factory ladder.

The core and determinism/replay tests are implemented. A task baseline and a
renderer are not part of this ADR.

## Consequences

- The factory ladder stays at `factory-v0.19`; `factory-v0.6` unchanged.
- The drone world is experimental until a task and baselines pass their gates.
- Human play data can be recorded with the same replay format; the renderer is a
  client, not the state owner.
- A drone benchmark, renderer, or 3D/contact expansion requires a separate
  decision.

## Alternatives

- **Extend the factory world with physics.** Rejected: discrete/task-layer core
  and frozen benchmarks; high coupling.
- **Full 3D/contact robotics MVP.** Rejected: scope and determinism cost.
- **Data-only offline logs.** Rejected: no continuous/physics generator.
- **Freeze a drone benchmark now.** Rejected: no task baseline or renderer.
