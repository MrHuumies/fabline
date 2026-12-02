# RFC 0043 — Shared repair bay for sequential crews

- **Status:** accepted; Phase 1 implemented; 0149 baseline audit positive;
  Phase 2 local views deferred
- **Author:** FABLINE
- **Date:** 2026-12-02
- **Related:** ADR 0062, task card
  [`crew-shared-sequential.md`](../tasks/crew-shared-sequential.md), experiments
  0114/0142/0143/0149
- **Predecessor:** `factory-v0.6` two-crew sequential challenge; 0148 one-shot
  shared-kit pilot (control; not promoted)

## Summary

Add a task-layer **three-crew sequential repair** environment with five failed
targets and **one shared repair bay**. At most one crew may choose `repair` per
decision step; the other two must move or wait. The task is sequential movement,
repair progress, and slot coordination, not a one-shot assignment.

Phase 1 uses a shared 35-feature observation. Phase 2 will add per-crew local
views and a report channel; that is a separate scope decision.

## Contract

- **Crews:** 3, task-layer positions; canonical factory hash unchanged.
- **Targets:** 5 failed wires selected by outage.
- **Actions:** per crew north/east/south/west/wait/repair; joint `6^3 = 216`.
- **Repair bay:** 1 slot; joint actions with more than one repair are masked.
- **Episode:** 600 ticks; decision interval 10; repair ticks 6.
- **Reward:** production score change plus progress/repair bonuses.
- **Success:** all five targets repaired within 600 ticks.
- **Observation:** tick, score, 3 crew positions, per-target failed state,
  distances from all 3 crews, progress, repaired fraction, budget (35 features).
- **Split:** seeds 110150–110154, 5 episodes each for the baseline audit.

## Baselines

| Baseline | Rule |
|---|---|
| noop | all crews wait |
| single_crew | crew 0 pursues the nearest target; others wait |
| greedy | each crew pursues its nearest failed target |
| assigned | distinct nearest assignment over 3 crews and 5 targets |
| random | uniform legal joint action |
| 3-slot assigned/greedy | same policy with the shared constraint removed |

## Gates

| Gate | Threshold |
|---|---|
| H1 coordination | best scripted ≥ single crew +10 |
| H2 scripted success | best scripted success ≥0.60 |
| H3 slot pressure | 3-slot best scripted ≥ 1-slot best scripted +10 |
| H4 replay | frozen world hash unchanged |
| H5 cost | seeds/episodes/slot settings reported |

## Risks

- The 600-tick budget is a design choice to make one slot solvable.
- The 1-slot constraint is strong; a 2-slot variant is a different task.
- Phase 1 has full observation; it does not test communication.
- A learned policy may collapse; that is a method result, not a task change.
- Task-layer crews are not canonical world entities.

## Alternatives

- **One-shot shared kits (0148).** Rejected: greedy matches the oracle.
- **Two slots (0148 pilot).** Rejected for Phase 1: slot gap only 5.6 at 500
  ticks; one slot gives a 42.4-point gap at 600 ticks.
- **Local views in Phase 1.** Rejected: keep the resource-contention effect
  clean; add views in Phase 2.

## Phase 1 result

Assigned 84.4 / 1.00, greedy 70.4 / 1.00, single 26.8 / 0.28, random 0.0; 3-slot
ceiling 126.8. Slot gap 42.4. H1–H5 pass; task valid, no freeze.
