# World card — 2D drone world

- **World ID:** `drone`
- **Version:** 0.1.0
- **Status:** MVP deterministic core + waypoint task (0165) + BC/DAgger
  baseline (0166); no benchmark; renderer pending
- **RFC:** [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md)
- **Related:** [testbed](../testbed.md), [coverage map](../coverage-map.md)

## What it is

A minimal 2D point-mass drone world for continuous control, physics, partial
observability, multi-agent coordination, robustness, calibration, planning, and
offline data. It is a parallel world, not a factory benchmark.

## Canonical state

`DroneState` includes:

- seed, tick, width, height;
- ordered drones: id, position, velocity, battery, alive;
- targets: one waypoint per drone;
- circular obstacles;
- wind;
- done, success, score.

`state_hash()` is the canonical hash. `render_state()` is a read-only projection.

## Action and observation

- **Action:** per-drone continuous thrust vector in `[-1, 1]^2`, clipped.
- **Observation (MVP):** global vector: tick/score, per-drone position,
  velocity, battery, alive, target offset, wind.
- **Success:** every live drone within the target radius.
- **Reward:** distance improvement plus a success bonus.

## Determinism

- All randomness from `random.Random(seed)` on reset.
- Fixed timestep; ordered drone IDs; no global RNG or wall clock.
- Same seed + action log gives the same state hash.
- Tests cover reset/step determinism, interleaved-world isolation, replay, and
  read-only render state.

## Replay and human data

`DroneReplay` carries:

- world/version, seed;
- per-step joint thrust actions;
- metadata (source, operator, notes).

A future human-play recorder writes the same format; the renderer reads
`render_state()` and never mutates state. The replay format is the contract for
human demonstrations.

## First task — global waypoint (0165)

PD reaches 1.00 success / 10.3105 score in 364.6 steps; BC 0.90 / 9.2723;
two DAgger rounds 1.00 / 10.31046 / 366.1, matching PD; hover/random fail every
seed; replay hashes match. The learned baseline saturates the task; sensors and
obstacles are next. See [`tasks/drone-waypoint.md`](../tasks/drone-waypoint.md).

## CLI

```bash
.venv/bin/python -m fabline drone-smoke --seed 7 --steps 100 \
  --drones 2 --obstacles 2
.venv/bin/python -m fabline drone-waypoint --out results/drone-waypoint
.venv/bin/python -m fabline drone-bc --out results/drone-bc
```

## Planned tasks

1. global waypoint/hover control;
2. local range/bearing navigation;
3. multi-drone coverage/formation with communication;
4. wind/mass/sensor robustness;
5. offline flight-log control;
6. next-state/world model.

## Non-goals

- full 3D/attitude/contact/manipulation;
- photoreal rendering or sim-to-real claims;
- mixing drone and factory scores;
- freezing a benchmark before a task baseline.

## Limitations

- Point-mass/holonomic; no attitude or contact.
- Circular obstacles; no occlusion model yet.
- No sensor noise/delay in the MVP.
- No task baseline or benchmark yet.
- Renderer/human recording is planned, not implemented.
