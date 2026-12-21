# RFC 0053 — Drone actuation-delay contract

- **Status:** accepted; deterministic task-layer actuation-delay queue;
  canonical state/physics unchanged; no benchmark freeze
- **Date:** 2026-12-19
- **Related:** RFC 0046, RFC 0048, RFC 0052, ADR 0067, ADR 0114,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-formation-convoy.md), experiment 0230

## Summary

Define a deterministic, explicit task-layer actuation-delay adapter for drone
policies. A fixed per-drone FIFO queue of length `delay_steps` delays every
commanded 2D thrust action by `delay_steps` fixed ticks before it is applied
to `DroneWorld.step`. `delay_steps = 0` reproduces existing immediate-action
behavior exactly. The canonical state, physics, collision contract, state
hashes, and frozen benchmarks are unchanged.

## Motivation

The world card lists actuator-delay coverage as open. Wind and observation
noise have task/robustness studies (0177–0179, RFC 0052), but no explicit
delay contract for actuation. A deterministic delay queue lets us map how
scripted and learned controllers tolerate delayed actuation without putting
ML concerns or hidden state into the simulation core.

## Contract

- `delay_steps` is a non-negative integer task-layer parameter. At episode
  start the queue contains `delay_steps` zero action arrays of shape
  `(n_drones, 2)`. On each fixed tick the policy requests an action array
  (clipped to `[-1, 1]` per component as usual); the oldest queued action is
  applied to `DroneWorld.step`, and the new requested action is appended.
- `delay_steps = 0` applies the requested action immediately; no queue is used.
- The queue is deterministic and contains no randomness. No global RNG or
  wall-clock behavior is introduced. The canonical `DroneState`/`DroneWorld`
  contract is unchanged; the delay affects only which action is passed to
  `step`.
- `DroneReplay` records the **applied** actions at each tick and metadata
  including `delay_steps`; replaying the recorded applied actions with the same
  world config reproduces the exact canonical state hash.
- Task success (e.g., formation/corridor constraints) is evaluated on the
  canonical post-step state exactly as before; `world_success`, collisions,
  formation/corridor violations, min separation, peak formation radius, steps,
  score, and final distance are reported separately.

## Test plan

- Unit tests: config validation (non-negative sorted unique delays, delay less
  than max steps, replay delay), FIFO queue semantics (initial zeros, delayed
  applied action), zero-delay identity, deterministic repeated evaluation, and
  exact delay replay hash via the smoke run.
- 0230 formation-convoy delay sweep: train clean 17-feature local BC/DAgger
  under delay 0, evaluate teacher, independent PD, hover, random, local BC, and
  local DAgger across delays `{0,1,2,3,5,8,10,12,15,20,25,30}` on fresh seeds;
  report task/world success, collisions, formation/corridor violations, min
  separation, peak formation radius, steps, score, exact replay.
- Report mixed/negative results honestly; do not tune delays, budgets, gates,
  or formal seeds on test.

## Implementation status (2026-12-19)

- 0230 formal: teacher 1.00 task/world / 0 collisions / 0 violations through
  delay 25, breaks at delay 30 (0.00 / violations 0.95 / peak 12.78); local
  DAgger 1.00 / 0 / 0 through delay 15, delay 20 0.90 task / world 1.00 / 0
  collisions / formation violations 0.10 / peak 11.15, delay 25 0.00 /
  collisions 0.10 / violations 0.95, delay 30 0.00 / collisions 1.00 /
  violations 1.00; local BC 0.00 all delays; independent 0.00 / collisions
  1.00; hover/random 0.00. H6 local DAgger robust through delay 20 fails (8/9
  gates); replay exact delay 20 seed 460150; **mixed** result; no benchmark
  freeze.
- 0236 moving-formation delay sweep under the same contract: teacher 1.00/0/0
  through delay 20, 0.95 at 25, breaks at 30; local DAgger 0.95 at delay 0–3,
  1.00 at 5, 0.95 at 8–10, 0.85 at 12, 0.75/0.20 collisions at 15, 0.65/0.30
  formation violations at 20 (peak 11.69), fails 25–30; local BC 0.00/0.05;
  H6 fails (8/9 gates); mixed; no benchmark freeze.
- 0237 moving-formation delay-augmented DAgger under the same contract:
  delayed DAgger 1.00 task/world / 0 collisions / 0 violations at every delay
  0–20 including held-out {1,3,5,10,15}; robust mean 1.00 vs control 0.905 vs
  delayed BC 0.46; high-delay mean 1.00 vs control 0.80; fails 25–30; all 12
  gates pass; positive; no benchmark freeze.

## Kill or rescope if

- delay changes canonical state hashes or breaks replay determinism;
- delay requires hidden simulation state or global RNG;
- zero-delay behavior differs from existing task contracts;
- a benchmark freeze or frozen `drone-v0.1` change is implied.
