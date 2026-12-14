# ADR 0078 — Add moving targets and a delayed-report task

- **Status:** accepted; experimental world/task-layer extension; learned
  moving-target receiver saturated (0191); no benchmark freeze
- **Date:** 2026-12-11
- **Related:** RFC 0048, RFC 0047, ADR 0077,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-report.md), experiments 0190–0191

## Context

The noisy partial report (0187) adds channel noise but the target is static.
A delayed exact position is still exact, so delay is not a meaningful channel
perturbation. The drone world has no moving targets, and adding one changes
canonical state, physics, replay, and every task's state hash if handled
carelessly.

## Decision

Add optional constant-velocity targets:

- `DroneConfig.target_velocities` and `DroneState.target_velocities` are empty
  for static tasks and must match `n_drones` otherwise.
- The fixed step advances targets and reflects velocity at the plane bounds.
- Canonical state includes target velocities only when non-empty, preserving
  static hashes.
- Add `world.drone.moving-report.v1`: one target moving at `(0.8, 0)` from
  `(62, 50)`, one full-position report, 30-step delivery delay, lead vs naive
  receivers.

The static target, report, and reward contracts are unchanged.

## Consequences

- 0190 gives the first delay-sensitive communication audit: lead 1.00 / 10.2704
  / 926.0; naive 0.00; immediate lead 1.00; no report 0.00; all nine gates pass.
- The lead receiver needs velocity feedforward and drag compensation; a static
  potential controller lags and fails.
- The final distance is 0.96 against a 1.0 radius, so the success margin is
  tight.
- Lead and immediate tie because the motion model compensates the delay exactly;
  the audit is about motion prediction more than delay sensitivity.
- A 31-feature feed-forward receiver (0191) reaches BC 1.00 and DAgger 1.00,
  matching the lead; the task is easy once report, elapsed time, and velocity
  are observable.
- The delay sweep (0192) is flat: lead 1.00 and naive 0.00 at delays 0–90. Exact
  compensation makes delay irrelevant; a less predictable path is needed for a
  delay-sensitivity task.
- The fast regime (0193) makes delay matter: velocity 1.8, 600 steps; lead falls
  1.00 → 0.95 → 0.60 → 0.45 at delays 0/30/60/90, naive stays 0.00. This is a
  scope condition, not a new mechanic.
- The learned long-delay receiver (0194) trained at delay 90 reaches DAgger
  0.80/0.50 at delays 60/90, beating the lead's 0.60/0.45. H1 was mis-specified,
  so the run is formally mixed; no gate was changed after the block.
- The canonical field is conditional, so existing static task hashes and replay
  results are unchanged.
- No learned reporter; no benchmark freeze.

## Alternatives

- **Task-layer target motion without state.** Rejected: it would hide updates in
  an adapter and break the canonical-state invariant.
- **Delay with a static target.** Rejected: the payload would not age.
- **Circular or bouncing patrol.** Deferred: constant velocity with a single
  bound check is the smallest useful mechanic.
- **Freeze a benchmark now.** Rejected: one scripted lead policy, one saturated
  learned receiver, one target path, one delay, and no expected-summary/runner
  surface.
