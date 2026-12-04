# ADR 0070 — Add the target-search drone task

- **Status:** accepted; experimental task-layer observation limit; no benchmark
  freeze
- **Date:** 2026-12-04
- **Related:** RFC 0046, ADR 0067, ADR 0068, ADR 0069,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-target-search.md), experiment 0172
- **Predecessor:** the offset-gap task (0170) is a spatial diagnostic, but its
  target offset is globally visible; limited-data BC is separate (0171).

## Context

World #2 has local range sensing, but the target offset is always globally
visible. A real partial-observation task needs the target to be unknown until
the drone finds it. That changes the information available to the policy while
keeping the world deterministic and the task scripted-solvable.

## Decision

Add `world.drone.target-search.v1` as an experimental **task-layer observation
limit**:

- reuse the offset-gap wall layout;
- zero the target offset when the target is beyond a 30-unit beacon range;
- scripted search policy moves toward `(100, 50)` until the target is visible,
  then uses target attraction plus ray repulsion;
- canonical `DroneState` still contains the target; the observation adapter
  hides it;
- task config and replay metadata carry the beacon and virtual target.

The world step function and factory ladder do not change. The task is not frozen
and has no expected-summary/runner surface.

## Consequences

- 0172 gives a valid target-search diagnostic: search 1.00 / 10.3715 / 414.1 vs
  random 0.00; the target is hidden at reset on all 20 seeds.
- Privileged PD still sees the global target and is reported only as a
  comparison, not as an observation-limited baseline.
- A disclosed BC pilot saturates with full data (1.00) and reaches 0.70 with five
  episodes; DAgger recovers 1.00. It is not promoted here.
- The task is one fixed layout and one beacon range, not a general search
  benchmark.
- A benchmark freeze, renderer, or multi-layout suite requires a separate
  decision.

## Alternatives

- **Keep the target globally visible.** Rejected: not partial observability.
- **Use a shorter beacon but no search policy.** Rejected: not scripted-solvable
  in the pilot.
- **Promote the BC pilot.** Rejected: full-data BC saturates; the 5-episode
  result is already covered by the data-efficiency experiment on the gap task.
- **Freeze a drone benchmark now.** Rejected: no multi-layout suite, no
  expected-summary/runner surface, and no observation-limited method challenge
  that BC fails at full data.
