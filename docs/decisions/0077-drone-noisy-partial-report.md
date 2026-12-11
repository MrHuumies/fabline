# ADR 0077 — Add a noisy partial-coordinate report task

- **Status:** accepted; experimental task-layer communication-noise contract;
  feed-forward receiver mixed/negative (0188), fixed-window GRU positive (0189);
  delay is handled by the separate moving-target task (0190); no benchmark
  freeze
- **Date:** 2026-12-11
- **Related:** RFC 0047, ADR 0076, ADR 0078,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-noisy-partial-report.md), experiments 0187–0190

## Context

The partial-coordinate report (0185) sends an exact target x and the learned
receiver (0186) learns a one-dimensional y search. It has no channel
perturbation. A delayed exact x is still exact while the target is static, so
delay is not meaningful yet. Bounded x-noise is the simplest noisy contract
that changes the receiver's search: a single line at the reported x can miss
the target when the error exceeds the target radius.

## Decision

Add `world.drone.noisy-partial-report.v1` as a task-layer variant:

- two drones, shared target `(82, 50)`, offset-gap wall;
- scout reports target **x only** when it first sees the target within 30;
- report x is corrupted by `uniform(-1.8, +1.8)` from
  `default_rng([seed, 7919])`;
- one message, no delay; no canonical-state channel;
- per-blind observation: 28 features (0185's 27 + noise bound / width);
- scripted band receiver searches `report_x - 1.8`, `report_x`, and
  `report_x + 1.8`, sweeping y over `[0, 100]`;
- no learned receiver/reporter in this decision.

The world step function and canonical state do not change. The report and noise
remain task-layer content and are reconstructed deterministically from
visibility, seed, and action replay.

## Consequences

- 0187 gives a clean noise diagnostic: noisy band 1.00 / 10.3734 / 1067.6;
  noisy single line 0.65 / 6.8549 / 3001.9; no report 0.00.
- 0188 is mixed: BC 0.55, three DAgger rounds 0.70, teacher 1.00; H3–H5 fail.
- 0189 is positive: a 12-step fixed-window GRU reaches BC 0.20 and DAgger 1.00 /
  10.3735 / 1518.7, matching the teacher; all eight gates pass. History resolves
  the phase ambiguity.
- The noise bound is covered by three lines because spacing 1.8 is less than
  2 × target radius. A larger bound needs more lines or a different search.
- This is one bounded uniform model on one axis, one target, one layout. It is
  not a general communication-noise or delay model.
- Delay is deferred in this task: the target is static. A delayed payload needs a
  moving target or different report semantics; 0190/ADR 0078 adds that task.
- A learned noisy receiver or reporter requires a separate pre-registration.
  The feed-forward receiver is closed at the 0188 budget; the fixed-window GRU
  (0189) is the positive recurrent baseline.
- No benchmark freeze.

## Alternatives

- **Use delay first.** Rejected for this task: an exact x is static, so delay
  does not alter the payload.
- **Add noise to the full-position report (0183).** Deferred: the full-position
  receiver already saturates, so the noise effect may not discriminate.
- **Use a coarse cell.** Deferred: the 2D search pilot was too slow.
- **Add a learned robust receiver now.** Deferred: the task audit should be
  valid first.
- **Freeze a benchmark now.** Rejected: one scripted receiver on one noise
  bound, the feed-forward receiver is mixed, the GRU is one window/layout, there
  is no learned reporter, and no expected-summary/runner surface.
