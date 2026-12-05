# ADR 0072 — Add a wind-shift robustness diagnostic

- **Status:** accepted; experimental OOD condition; no benchmark freeze
- **Date:** 2026-12-05
- **Related:** RFC 0046, ADR 0071,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-random-search.md), experiment 0177
- **Predecessor:** randomized-target search (0173) and its GRU baseline (0176)
  are nominal-wind only.

## Context

World #2 supports constant wind in `DroneConfig`, but the randomized-target
search task has only been evaluated at zero wind. A constant wind shifts the
drone off the nominal trajectory; a policy that ignores wind may fail even if
the target remains observable. This is a distinct robustness/OOD axis.

## Decision

Add a wind-shift **diagnostic condition** for `world.drone.random-search.v1`:

- wind `(0.4, 0)`;
- same layout, target distribution, and beacon range as 0173;
- wind-aware scripted teacher: base sweep action minus `wind / thrust_max`;
- nominal-trained GRU BC is an OOD reference;
- wind-trained GRU BC and wind DAgger are the recovery baselines.

The task ID, canonical state, and factory ladder do not change. The wind
condition is task-layer configuration and is recorded in the experiment and
replay metadata. No benchmark is frozen.

## Consequences

- 0177 gives a valid wind diagnostic: wind-aware teacher 1.00, uncompensated
  sweep 0.30, nominal GRU BC 0.15, wind GRU BC 0.85, wind DAgger 1.00.
- Wind is observable in the observation vector. Nominal training does not teach
  the policy to use it; wind-aware training does.
- Wind DAgger recovers teacher parity with 2×20 wind episodes.
- This is one wind vector on one layout. It is not a general robustness claim.
- A benchmark freeze, sensor-noise/dropout suite, or multi-wind suite requires a
  separate decision.

## Alternatives

- **Keep nominal-only search.** Rejected: it leaves the wind axis untested.
- **Use wind without a compensating teacher.** Rejected: the pilot teacher
  success drops to 0.30, so the task would not be scripted-solvable.
- **Train only on nominal data.** Rejected: nominal GRU BC is 0.15 on wind.
- **Freeze a drone benchmark now.** Rejected: one wind vector, one layout, no
  expected-summary/runner surface.
