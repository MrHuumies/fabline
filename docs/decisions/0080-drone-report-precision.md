# ADR 0080 — Add a cost-aware report-precision task

- **Status:** accepted; experimental task-layer report-content/cost contract;
  learned reporter matches oracle (0202); no benchmark freeze
- **Date:** 2026-12-15
- **Related:** RFC 0047, RFC 0048, ADR 0079,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-report-precision.md), experiment 0202

## Context

The bouncing-target report task (0195) reveals that reported velocity is
required after a boundary bounce. The scout always sends full state, so there is
no report-content/cost tradeoff. A cost-aware sender should pay for velocity
only when the episode needs it.

## Decision

Add `world.drone.report-precision.v1` as a task-layer precision/cost variant:

- no-obstacle bouncing target, speed 0.6, delay 30, 800 steps;
- episode starts near `(98, 50)` for even seeds and far `(60, 50)` for odd
  seeds;
- one report at first visibility, choosing:
  - `position` — `(x, y, send_tick)`, cost 1.0;
  - `state` — `(x, y, vx, vy, send_tick)`, cost 3.0;
- blind uses the lead receiver for state and the stale receiver (initial
  velocity) for position;
- net score = world score − report cost;
- learned reporter: 29-feature scout observation + MLPClassifier cloned from
  oracle labels (40 teacher episodes).

World step and canonical state are unchanged; precision/cost are task-layer.

## Consequences

- 0202: oracle 1.00 / net 8.3665 / cost 2.00; always-state 1.00 / 7.3665 /
  cost 3.00; always-position 0.50 / 4.3631 / cost 1.00; learned 1.00 / 8.3665 /
  cost 2.00. All ten gates pass.
- The learned reporter matches the oracle and gains +1.0 net score over
  always-state by sending position-only on far/pre-bounce episodes.
- Position-only fails near-boundary episodes; precision is not optional.
- One start pair, one speed, one delay, one cost pair: not a general report-cost
  model.
- No benchmark freeze.

## Alternatives

- **Binary send/no-send cost.** Deferred: no-report fails, so sending is always
  optimal.
- **Noisy scout observations.** Implemented as the separate
  `world.drone.noisy-report-precision.v1` task (ADR 0081, experiment 0203);
  this task isolates the precision/cost decision.
- **Freeze a benchmark now.** Rejected: one saturated reporter rule and one
  start/cost pair, no expected-summary/runner surface.
