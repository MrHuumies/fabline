# ADR 0071 — Add the randomized-target search drone task

- **Status:** accepted; experimental task-layer search task; no benchmark freeze
- **Date:** 2026-12-05
- **Related:** RFC 0046, ADR 0069, ADR 0070,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-random-search.md), experiments 0173–0174
- **Predecessor:** target-search (0172) uses a fixed target and a fixed virtual
  point, which makes the search easy.

## Context

The fixed-target search task hides the target but always places it near the
same right-side point. A fixed virtual target and a simple approach solve it.
Randomizing the target's vertical position turns the task into a real search:
the policy must sweep the region after passing the wall.

## Decision

Add `world.drone.random-search.v1` as an experimental **task-layer** search
variant:

- target x=82, target y ~ U(20,80); target hidden beyond a 30-unit beacon;
- reuse the offset-gap wall;
- scripted sweep policy: virtual point `(100,40)`, then `(72,40)`, then vertical
  sweep 15–85; switch to target when visible;
- canonical `DroneState` carries the target; the observation adapter hides it;
- task config and replay metadata carry the target range and beacon.

The world step function and factory ladder do not change. The task is not frozen
and has no expected-summary/runner surface.

## Consequences

- 0173 gives a valid search task: sweep 1.00 / 10.3918 / 483.8 vs random 0.00;
  target hidden at reset 20/20.
- 0174 gives the strongest BC/DAgger separation in world #2: BC 0.05 vs DAgger
  1.00 with 100 teacher episodes.
- A 4-frame stack (0175) lifts BC to 0.50; a 12-step GRU (0176) reaches 0.70
  BC with 20 teacher episodes and 1.00 with one DAgger round ×10. The GRU is
  fixed-window, not a full-episode hidden-state policy.
- The observation has no explicit sweep-direction flag. DAgger's feedforward
  policy recovers using position and velocity; frame-stack and GRU results show
  history helps, but do not prove full recurrence is required.
- The task is one fixed layout and target distribution, not a general search
  benchmark.
- A benchmark freeze, renderer, multi-target suite, or recurrent comparison
  requires a separate decision.

## Alternatives

- **Keep fixed-target search (0172).** Rejected as sufficient: a fixed virtual
  point makes it easy.
- **Use multiple targets or decoys.** Deferred: larger task/world change.
- **Use a recurrent policy first.** Deferred: test whether a frame-stack or
  recurrent model beats the feedforward DAgger policy before adding complexity.
- **Freeze a drone benchmark now.** Rejected: no multi-target/layout suite, no
  expected-summary/runner surface, and the search task is still one fixed
  distribution.
