# ADR 0075 — Add a one-shot scout/follower report task

- **Status:** accepted; experimental task-layer communication contract; no
  benchmark freeze
- **Date:** 2026-12-09
- **Related:** RFC 0047, RFC 0046, ADR 0074,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-scout-report.md), experiment 0183

## Context

The two-drone search task (0181/0182) has a centralized joint policy, but no
communication contract. A minimal communication task needs one agent with
information the other lacks. The scout/follower split provides that without
changing world physics.

## Decision

Add `world.drone.scout-report.v1` as a task-layer task:

- two drones, one shared target `(82, 50)`, offset-gap wall;
- scout index 0 has a target sensor; blind index 1 does not;
- one report per episode: target position when the scout first sees the target
  within 30 units;
- per-drone 28-feature local observation with role/report flags and report
  offset;
- scripted scout/follower baseline; no learned reporter or receiver.

The world step function, canonical state, and factory ladder do not change. The
report is reconstructed deterministically from the scout's visibility and the
stored actions; it is not canonical state.

## Consequences

- 0183 gives a clean communication diagnostic: with report 1.00 / 10.37 / 448.6;
  without report 0.00; one report per episode.
- A learned receiver (0184) saturates at 1.00; it is a baseline, not a challenge.
- The report is necessary at this layout; the blind drone has no target sensor.
- This is not a general communication model. It is one message, one direction,
  one target, one layout.
- A learned reporter, delayed/noisy channel, or multi-report protocol requires a
  separate RFC/ADR.
- No benchmark freeze.

## Alternatives

- **Centralized joint policy only.** Rejected for this task: it does not test a
  communication channel.
- **Broadcast every step.** Deferred: one-shot is the minimal contract.
- **Blind drone sees target position globally.** Rejected: no communication
  benefit.
- **Add realistic radio/latency first.** Deferred: start with a deterministic
  one-shot channel.
- **Freeze a benchmark now.** Rejected: no learned reporter/receiver, no
  expected-summary/runner surface.
