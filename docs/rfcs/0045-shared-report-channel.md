# RFC 0045 — Per-crew observations with a one-report channel

- **Status:** accepted; Phase 2c implemented; 0163 audit positive; no benchmark
  freeze
- **Author:** FABLINE
- **Date:** 2026-12-03
- **Related:** RFC 0043/0044, ADR 0062/0064/0065, task cards
  [`crew-shared-local.md`](../tasks/crew-shared-local.md),
  [`crew-shared-report.md`](../tasks/crew-shared-report.md), experiments
  0159–0163
- **Predecessor:** Phase 2a union-local views are a control for reports (0162)

## Summary

Add **Phase 2c**: each crew sees only its own radius-10 target status/progress;
each crew reports one target per decision to the dispatcher. The dispatcher sees
only reported targets; unreported targets are unknown. Actions, reward, episode,
and the shared repair slot are unchanged.

This is a task-layer observation/communication contract, not canonical world
state.

## Contract

- 3 crews, 5 targets, 600 ticks, one repair slot, radius 10.
- Per-crew observation only; one report per crew per decision.
- Report rule: nearest visible failed target, or nearest visible target if none
  failed.
- Dispatcher sees reported status/progress and map distances; unreported targets
  are unknown.
- Report baselines: report assigned, report greedy, local single, random.
- Union-local and full-view assigned are comparators/oracles.

## Gates

| Gate | Threshold |
|---|---|
| H1 report coordination | best report ≥ single +10 |
| H2 report success | ≥0.60 |
| H3 communication cost | union-local ≥ best report +10 |
| H4 full-view gap | full ≥ best report +10 |
| H5 replay/hash | frozen hash unchanged |
| H6 cost | radius/seeds/episodes reported |

## Result

Report greedy 53.6 / 0.68; report assigned 45.6 / 0.68; single 26.8 / 0.28;
union-local 69.6 / 0.80; full 84.4 / 1.00; random 0.0. Communication cost 16.0;
full-view gap 30.8. H1–H6 pass.

## Risks

- The fixed nearest-failed report rule is a design choice; a learned reporter is
  a new method.
- The dispatcher sees map distances for reported targets; this is map knowledge,
  not local sensing.
- No learned reporter yet; report selection is the open question.
- Task-layer only; not canonical world state.

## Alternatives

- **Report memory on union views (0162).** Rejected: control; current union
  already shares views.
- **No report channel.** Rejected: Phase 2c needs communication to be
  meaningful.
- **Freeze now.** Rejected: no learned reporter and no expected-summary surface.
