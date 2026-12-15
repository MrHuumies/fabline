# ADR 0079 — Add a bouncing-target delayed report task

- **Status:** accepted; experimental task-layer turning-point contract; learned
  receiver saturated (0196); speed sweep (0197); cross-speed receiver negative
  (0198); multi-speed training mixed (0199); dense-speed positive (0200); delay ×
  speed grid (0201); no benchmark freeze
- **Date:** 2026-12-14
- **Related:** RFC 0048, ADR 0078,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-bouncing-report.md), experiments 0195–0201

## Context

The moving-target delayed report (0190) uses a straight-line target; a receiver
that knows the constant velocity can extrapolate. The delay sweep (0192) is flat
and the fast regime (0193) tests delay budget but still uses a straight line. A
turning point tests whether the receiver uses the reported velocity rather than
assuming the initial direction.

## Decision

Add `world.drone.bouncing-report.v1` as a task-layer turning-point variant:

- two drones, no obstacles, target starts `(98, 50)` with velocity `(0.6, 0)`;
- the target reflects at the plane bounds and is moving left when reported;
- the scout sends one report `(x, y, vx, vy, send_tick)`, delivered 30 steps
  later;
- the lead receiver uses the reported velocity and reflected prediction with a
  thrust-normalized velocity-feedforward controller (`kp=1.0`);
- stale uses the initial velocity; naive uses the reported point only;
- no learned receiver/reporter in this decision (the separate cost-aware
  precision task and learned reporter are ADR 0080).

The world step function does not change; target velocities remain canonical
state. The report and its velocity payload are task-layer content.

## Consequences

- 0195 gives a clean turning-point diagnostic: lead 1.00 / 10.4666 / 351.6;
  stale 0.00 / 0.4604 / 1.57; naive 0.00; no report 0.00; all nine gates pass.
- The reported velocity is necessary once the target has bounced.
- Removing obstacles isolates the turn; controller normalization is required.
- This is one speed, one bounce, one delay. It is not a general turning-point or
  delay result.
- A 31-feature feed-forward receiver (0196) reaches BC 1.00 / 10.4664 / 343.3,
  slightly faster than the teacher; BC saturates.
- The speed sweep (0197) shows stale velocity works at 0.2/0.4, drops to 0.35
  at 0.5, and fails at 0.6+; lead stays 1.00 throughout.
- The learned receiver trained at 0.6 (0198) reaches 1.00 in-distribution but
  0.00–0.20 cross-speed (mean 0.01); speed generalization fails.
- Multi-speed training (0199) reaches 1.00 at all train speeds and held-out
  0.7/0.9, but 0.00 at held-out 0.3; cross mean 0.889.
- Dense 0.1-grid training (0200) reaches DAgger 1.00 at all 17 eval speeds on
  fresh seeds 140150–140169; BC 0.90–1.00; all gates pass.
- The delay × speed grid (0201) is lead 1.00 in 24/25 cells, with 0.85 only at
  speed 1.0/delay 60; stale 1.00 at 0.2/0.4 and 0.00 at 0.6+.
- No learned reporter here; ADR 0080 adds the cost-aware report-precision task
  and a learned reporter; no benchmark freeze.

## Alternatives

- **Keep the straight-line task (0190/0193).** Rejected for this variant: a
  correct constant-velocity model makes the turn absent.
- **Use the plane boundary with obstacles.** Rejected for this task: the wall
  blocks the target/drone paths and confounds the turn.
- **Use the initial velocity in the report.** Rejected: the stale baseline
  already covers that failure mode.
- **Freeze a benchmark now.** Rejected: one scripted lead, one bounce, no
  learned receiver, no expected-summary/runner surface.
