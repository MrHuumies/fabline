# RFC 0044 — Local views for the shared repair bay

- **Status:** accepted; Phase 2a local-view audit positive (0159); Phase 2b
  report channel deferred
- **Author:** FABLINE
- **Date:** 2026-12-03
- **Related:** RFC 0043, ADR 0062/0064, task cards
  [`crew-shared-sequential.md`](../tasks/crew-shared-sequential.md),
  [`crew-shared-local.md`](../tasks/crew-shared-local.md), experiments 0149–0159
- **Predecessor:** Phase 1 full-observation shared bay

## Summary

Add a **Phase 2a local-view** variant of the shared repair bay. Target status
and repair progress are observable only when a crew is within radius 10;
distances from a crew that cannot see a target are zeroed. The action, reward,
episode, and shared-slot contracts stay the same.

This is a task-layer observation contract, not canonical world state. A
full-view assigned policy is a privileged oracle, not a local baseline.

## Contract

- Same 3 crews, 5 targets, 600 ticks, one shared repair slot.
- Local radius 10; target status/progress hidden outside the union of crew
  views.
- Distances from a non-visible crew to a target are zero.
- Local baselines: local assigned, local greedy, local single, random.
- Full-view assigned is an upper bound.
- Evaluation: seeds 110150–110154, 5 episodes each.

## Gates

| Gate | Threshold |
|---|---|
| H1 local coordination | local assigned ≥ single +10 |
| H2 local success | ≥0.60 |
| H3 information cost | full assigned ≥ local assigned +10 |
| H4 replay/hash | frozen hash unchanged |
| H5 cost | seeds/episodes/radius reported |

## Phase 2a result

Local assigned 69.6 / 0.80; local greedy 53.6 / 0.68; single 26.8 / 0.28;
full-view assigned 84.4 / 1.00; random 0.0. Information gap 14.8; H1–H3 pass.

## Risks

- Radius 10 is a design choice; a different radius is a different task.
- The local view masks status/progress, not target positions; this is a sensor
  task, not a search task.
- The full-view oracle is privileged; do not report it as a local baseline.
- No learned local policy yet; Phase 2b report channel is deferred.
- Task-layer only; not canonical world state.

## Alternatives

- **Freeze Phase 1.** Rejected by ADR 0063: hybrid learned result and missing
  Phase 2.
- **Report channel in Phase 2a.** Deferred: isolate the local-view information
  cost first.
- **Smaller/larger radius.** A different task; do not tune after 0159.
