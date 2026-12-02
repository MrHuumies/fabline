# ADR 0062 — Shared repair bay for sequential crews

- **Status:** accepted; Phase 1 implemented; 0149 baseline audit positive; no
  benchmark freeze
- **Date:** 2026-12-02
- **Related:** RFC 0043, experiments 0114/0142/0143/0148/0149,
  [task card](../tasks/crew-shared-sequential.md),
  [coverage map](../coverage-map.md)
- **Predecessor:** `factory-v0.6` remains the frozen two-crew challenge

## Context

The one-shot three-crew shared-kit pilot (0148) is a control: greedy matches the
2-kit oracle, and radius-10 views leave only a four-point gap. The missing
difficulty is **sequential contention**: three crews competing for a shared
repair resource over time.

## Decision

Add `factory.power.crew-shared-sequential.v1` as a task-layer Phase 1
environment:

- 3 crews, 5 failed targets, 600 ticks, 10-tick decisions, 6-tick repairs;
- **one shared repair slot**; joint actions with more than one repair are masked;
- shared 35-feature observation; no local views in Phase 1;
- baselines single, greedy, assigned, random; 3-slot diagnostic;
- gates H1–H5 as in experiment 0149.

The baseline audit is positive: assigned **84.4 / 1.00**, greedy **70.4 / 1.00**,
single **26.8 / 0.28**, random **0.0**; 3-slot ceiling **126.8**; slot gap
**42.4**. H1–H5 pass.

## Consequences

- The shared slot is a real constraint: removing it gains 42.4 points.
- The task is valid and solvable by scripted control; no learned baseline yet.
- Phase 1 is full-observation; local views/communication remain Phase 2.
- The task is not frozen; `factory-v0.6` and the frozen ladder are unchanged.
- A learned BC/CTDE/VOI policy is a new pre-registration.

## Alternatives

- **Promote the one-shot shared-kit task.** Rejected: 0148 control.
- **Use two slots at 500 ticks.** Rejected: slot gap 5.6, too weak.
- **Freeze Phase 1 now.** Rejected: no learned baseline and no scope review.
- **Lower H2/H3.** Rejected: gates pass without lowering.

## Follow-ups

- [ ] Add a learned baseline on Phase 1 (joint BC, factored BC, or CTDE).
- [ ] Phase 2 local views and report channel, if scoped.
- [ ] Decide separately whether the task becomes a benchmark.
