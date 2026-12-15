# ADR 0081 — Add a noisy partial-observation report-precision task

- **Status:** accepted; experimental task-layer noisy report-precision
  decision contract; learned cost-aware reporter works (0203), but the
  25-feature view has a scout-state geometry leak found by the 0204 audit;
  no benchmark freeze
- **Date:** 2026-12-15
- **Related:** RFC 0047, RFC 0048, ADR 0079, ADR 0080,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-noisy-report-precision.md), experiment 0203

## Context

The 0202 cost-aware report-precision task gives the reporter the true target
velocity in its 29-feature observation, so the learned MLP trivially learns
the velocity-sign rule and matches the oracle. A harder reporter test must
remove direct velocity and add observation noise while keeping the
cost-vs-precision tradeoff well-defined.

## Decision

Add `world.drone.noisy-report-precision.v1` as a task-layer noisy
report-precision variant:

- no-obstacle bouncing target, speed 0.6, delay 30, 800 steps;
- target x starts in `{60, 96, 98, 99}` by `seed % 4`, y=50; starts 60/96
  report pre-bounce, starts 98/99 report post-bounce;
- one report at first visibility, choosing `position` (cost 1) or `state`
  (cost 3);
- reporter decision observation: scout own 6 features (no target-relative
  leak), 16 rays, noisy target x/y (±1.0 uniform deterministic per episode),
  tick/max_steps; no target velocity;
- selected payload generated from canonical target state at send time; noise
  affects the decision observation only;
- learned reporter: 40 teacher episodes (seeds 31000–31039), `StandardScaler` +
  `MLPClassifier(64, 64)`, action state iff predicted post-bounce probability
  ≥ 0.20 (payoff-derived threshold).

World step and canonical state are unchanged; noise, precision choice, and
cost are task-layer.

## Consequences

- 0203: oracle 1.00 / net 8.4126 / cost 2.00; always-state 1.00 / 7.4126 /
  cost 3.00; always-position 0.50 / 4.4080 / cost 1.00; learned 1.00 /
  8.3126 / cost 2.10. All ten gates pass.
- The learned reporter saves +0.90 net over always-state and lands 0.10 below
  oracle with noisy position-only observation.
- The payoff-derived 0.20 threshold matters: argmax-style thresholds can miss
  a post-bounce episode (pilot 0.95 success at 0.40).
- Noise affects only the decision stream; selected report payloads use
  canonical state.
- One start set, noise bound, threshold, speed, delay, and cost pair: not a
  general noisy-report model.
- **0204 audit caveat:** full 25-feature view leaks target position through
  scout position + fixed report range; see ADR 0082 for the leak-free view and
  noise boundary.
- No benchmark freeze.

## Alternatives

- **Use the true velocity in the reporter observation.** Rejected: 0202
  already does this and saturates on the velocity-sign rule.
- **Corrupt the payload with sensor noise.** Rejected for this slice: it would
  confound report precision with controller tracking noise. A payload-noise
  task is a separate pre-registration.
- **Freeze a benchmark now.** Rejected: one start set/noise level, no
  expected-summary/runner surface.
