# Task card — per-crew report channel

- **Task ID:** `factory.power.crew-shared-report.v1`
- **Version:** 0.1.0
- **Status:** Phase 2c audit positive (0163); learned reporter negative (0164);
  no frozen benchmark
- **World:** `factory-0.1.0` + wired power (task-layer crews)
- **Owner:** FABLINE
- **Date:** 2026-12-03
- **Closeout:** [`0066-close-shared-bay-line.md`](../decisions/0066-close-shared-bay-line.md)
- **RFC:** [`0045-shared-report-channel.md`](../rfcs/0045-shared-report-channel.md)
- **ADR:** [`0065-shared-report-channel.md`](../decisions/0065-shared-report-channel.md)
- **Related:** local-view task, experiments 0159–0163

## Phenomenon

Three crews repair five failed wires through a single shared slot. Each crew sees
only its own radius-10 target status/progress and can report one target per
decision to the dispatcher. The dispatcher sees only reported targets. The task
tests constrained communication and report selection, not just local sensing.

## Contract

- 3 crews, 5 targets, 600 ticks, one repair slot.
- Per-crew radius-10 observation.
- One report per crew per decision: nearest visible failed target, else nearest
  visible target.
- Dispatcher sees reported status/progress and map distances; unreported targets
  are unknown.
- Actions/reward unchanged; joint `6^3 = 216`.
- Success: all five targets repaired within 600 ticks.
- No action-level messages.

## Baselines

| Baseline | Rule |
|---|---|
| report assigned | distinct assignment over reported failed targets; explore unknown |
| report greedy | nearest reported failed target per crew; explore unknown |
| local single | crew 0 only |
| random | uniform legal joint action |
| union-local assigned | Phase 2a comparator |
| full assigned | privileged full-view oracle |

## Results — 0163

Seeds 110150–110154, 5 episodes each; radius 10.

| Policy | Score | Success |
|---|---:|---:|
| full assigned (oracle) | **84.4** | **1.00** |
| union-local assigned (oracle) | **69.6** | **0.80** |
| **report greedy** | **53.6** | **0.68** |
| report assigned | 45.6 | 0.68 |
| local single | 26.8 | 0.28 |
| random | 0.0 | 0.00 |

Communication cost vs union-local: **16.0**; full-view gap: **30.8**.

## Gates

| Gate | Threshold | 0163 |
|---|---|---|
| H1 report coordination | best report ≥ single +10 | pass, +26.8 |
| H2 report success | ≥0.60 | pass, 0.68 |
| H3 communication cost | union ≥ report +10 | pass, +16.0 |
| H4 full-view gap | full ≥ report +10 | pass, +30.8 |
| H5 replay/hash | frozen hash unchanged | pass |
| H6 cost | radius/seeds/episodes reported | pass |

## Learned reporter (0164)

A centralized joint-report tuple critic scores 20.8 / 0.20 vs report greedy
53.6 / 0.68, report assigned 45.6 / 0.68, union-local 69.6 / 0.80, and full
84.4 / 1.00. H3/H4/H5 fail; the learned-reporter line is closed at this
representation. See
[`experiments/0164-shared-reporter`](../experiments/0164-shared-reporter/summary.md).

## Known pitfalls

- The nearest-failed report rule remains stronger than the learned tuple critic
  (0164).
- Map distances for reported targets are known; this is not local sensing.
- No action-level messages; reports are automatic.
- No exploration-aware reporter; unseen targets remain a gap.
- Task-layer only; not canonical world state.
- Not part of the frozen ladder.

## Next

1. A different communication objective or graph/uncertainty-aware assignment is
   a new pre-registration.
2. A per-crew observation + action-level message task is a separate contract.
3. A freeze decision requires a separate review.

## Version

`factory.power.crew-shared-report.v1` / 0.1.0. Not a frozen benchmark.
