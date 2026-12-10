# ADR 0076 — Add a partial-coordinate report task

- **Status:** accepted; experimental task-layer bandwidth contract; learned
  receiver positive (0186); no benchmark freeze
- **Date:** 2026-12-10
- **Related:** RFC 0047, ADR 0075,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-partial-report.md), experiments 0185–0186

## Context

The one-shot scout/report task sends the full target position, and the learned
receiver saturates immediately (0184). A bandwidth-limited message needs a
receiver behavior that is not a single homing vector. Reporting only the target
x coordinate forces a one-dimensional search along y.

## Decision

Add `world.drone.partial-report.v1` as a task-layer variant:

- two drones, shared target `(82, 50)`, offset-gap wall;
- scout reports only the target **x** when it first sees the target within 30;
- blind follower has no target sensor and searches the y line at the reported x;
- one message, no delay/noise; report payload is a scalar x;
- per-blind observation: 27 features (own 8 + 16 rays + role/report flags +
  reported x);
- scripted partial-report teacher; learned receiver (0186); no learned reporter.

The world step function and canonical state do not change. The report remains
task-layer content and is reconstructed deterministically from visibility and
action replay.

## Consequences

- 0185 gives a clean bandwidth diagnostic: partial report 1.00 / 10.3730 /
  1380.4; no report 0.00.
- 0186 learns the receiver: BC 0.00, two DAgger rounds 1.00 / 10.3730 / 1413.4,
  matching the teacher; all eight gates pass.
- The receiver must search y; it is not a one-step homing policy.
- This is one scalar on one axis, one target, one layout. It is not a general
  bandwidth-limited communication model.
- A learned reporter or a two-axis/coarse/delayed report requires a separate
  pre-registration.
- No benchmark freeze.

## Alternatives

- **Keep full-position report (0183).** Rejected for this task: receiver
  saturates immediately.
- **Send a coarse 2D cell.** Deferred: the 2D search pilot was too slow.
- **Send only y instead of x.** Symmetric; deferred.
- **Add delay/noise first.** Deferred: bandwidth is the cleaner scalar
  limitation.
- **Freeze a benchmark now.** Rejected: the learned receiver is feed-forward on
  one layout, there is no learned reporter, and no expected-summary/runner
  surface.
