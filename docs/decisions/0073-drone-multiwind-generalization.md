# ADR 0073 — Add a multi-wind generalization diagnostic

- **Status:** accepted; experimental robustness generalization condition; no
  benchmark freeze
- **Date:** 2026-12-05
- **Related:** RFC 0046, ADR 0072,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-random-search.md), experiment 0178
- **Predecessor:** the wind-shift diagnostic (0177) trains on one wind vector
  `(0.4, 0)` and evaluates on the same vector.

## Context

0177 shows that wind-aware training recovers a policy under `(0.4, 0)`, but it
does not test whether that training generalizes across wind magnitudes or
directions. A multi-wind suite is a distinct robustness/generalization question.

## Decision

Add a multi-wind diagnostic on `world.drone.random-search.v1`:

- train on six x-axis winds: ±0.2, ±0.4, ±0.6;
- evaluate on held-out x-axis magnitudes `(0.5, 0)`, `(-0.5, 0)`;
- report a diagonal direction `(0.3, 0.3)` as an ungated challenge;
- use the wind-aware sweep teacher and the same fixed-window GRU;
- multi-wind BC and multi-wind DAgger are the method baselines.

The task ID, canonical state, world step function, and factory ladder do not
change. The condition is task-layer configuration and replay metadata.

## Consequences

- 0178 pilot: teacher 1.00, single-wind BC 0.00, multi-wind BC 0.925, multi-wind
  DAgger 1.00 on held-out x-axis winds.
- Diagonal challenge: multi BC 0.15, multi DAgger 0.50; it is reported, not
  gated, because the direction is outside the training axis.
- Follow-up 0179 adds diagonal training: BC is mixed (0.60 x-axis, 0.475
  diagonal), but DAgger reaches 1.00 on both.
- The result supports cross-magnitude generalization on one axis, not general
  wind robustness.
- A benchmark freeze, sensor-noise suite, or multi-direction training suite
  requires a separate decision.

## Alternatives

- **Keep the single-wind diagnostic (0177).** Rejected: it cannot separate
  wind-specific from cross-wind learning.
- **Train on all directions and evaluate only x-axis.** Rejected for 0178: it
  would hide the direction challenge.
- **Gate the diagonal challenge.** Rejected: the training distribution has no
  diagonal direction; it is exploratory.
- **Freeze a drone benchmark now.** Rejected: one axis, one layout, no
  expected-summary/runner surface.
