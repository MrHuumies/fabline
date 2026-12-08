# ADR 0074 — Add a two-drone, two-target search task

- **Status:** accepted; experimental multi-agent task; no benchmark freeze
- **Date:** 2026-12-08
- **Related:** RFC 0046, ADR 0071,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-multitarget-search.md), experiment 0181
- **Predecessor:** single-drone randomized search (0173) and its recurrent
  baselines (0174–0180) are single-agent.

## Context

World #2 supports 1–64 drones, but the task ladder has been single-drone. A
minimal multi-agent task can test joint success and hidden-target search without
adding communication, collision, or assignment mechanics. Two drones with two
hidden targets through a shared gap is the smallest useful step.

## Decision

Add `world.drone.multitarget-search.v1` as an experimental task-layer task:

- two drones, two targets at `(82, 30)` and `(82, 70)`;
- both target offsets hidden beyond 30 units;
- reuse the offset-gap wall and 16-ray sensor;
- scripted policy: independent per-drone virtual pass, gap, and vertical sweep;
- success requires both drones within their targets;
- canonical `DroneState` carries both drones and targets; the task config and
  replay metadata carry target positions and beacon range.

The world step function and factory ladder do not change. The task is not frozen
and has no expected-summary/runner surface.

## Consequences

- 0181 gives a valid multi-agent search audit: sweep 1.00 / 10.3881 / 594.0 vs
  random 0.00; targets hidden at reset 20/20.
- The scripted policy is independent per drone. It does not demonstrate
  communication, assignment, or collision coordination.
- Centralized joint BC/DAgger (0182) is positive (BC 0.50, DAgger 1.00); it is a
  centralized policy, not communication or assignment.
- Shared reports or drone-drone collision require separate tasks/mechanics.
- A benchmark freeze requires a learned baseline and a broader task suite.

## Alternatives

- **Keep single-drone search.** Rejected: it does not test joint success.
- **Add communication/report channels first.** Deferred: start with independent
  hidden-target search.
- **Add drone-drone collision.** Deferred: new world mechanic and RFC.
- **Freeze a drone benchmark now.** Rejected: no learned joint baseline, no
  expected-summary/runner surface, and no communication/assignment surface.
