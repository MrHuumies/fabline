# ADR 0065 — Per-crew observations with a one-report channel

- **Status:** accepted; Phase 2c implemented; 0163 audit positive; no benchmark
  freeze
- **Date:** 2026-12-03
- **Related:** RFC 0045, ADR 0064, experiments 0159–0163,
  [task card](../tasks/crew-shared-report.md),
  [scope review](../coverage-review-shared-bay.md)
- **Predecessor:** Phase 2a local views; 0162 report-memory control

## Context

Phase 2a shares the union of current crew views; a report-memory channel on that
contract is a control (0162). To make communication meaningful, each crew must
have a private view and a limited report channel.

## Decision

Add `factory.power.crew-shared-report.v1` as a task-layer Phase 2c diagnostic:

- per-crew radius-10 observation, one report per crew per decision;
- dispatcher sees only reported targets;
- fixed report rule: nearest visible failed target, else nearest visible target;
- report assigned/greedy/single/random baselines; union-local and full-view
  oracles;
- gates H1–H6 as in 0163.

The audit is positive: report greedy **53.6 / 0.68**, union-local 69.6 / 0.80,
full 84.4 / 1.00, communication cost **16.0**, full-view gap **30.8**. A
centralized joint-report critic is negative: 20.8 / 0.20 (0164).

## Consequences

- The one-report channel is a real constraint; report selection matters.
- A learned reporter is negative at this representation; a different
  communication objective is the next method; no freeze.
- Phase 2c is task-layer and uses map distances for reported targets.
- `factory-v0.6` and the frozen ladder are unchanged.

## Alternatives

- **Keep Phase 2a union.** Rejected: reports are redundant (0162).
- **Add action-level messages.** Deferred: this channel changes observation, not
  the action space.
- **Freeze now.** Rejected: no learned reporter/expected summary.
