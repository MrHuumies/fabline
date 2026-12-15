# ADR 0082 — Audit the noisy-report observation leak and sweep noise

- **Status:** accepted; diagnostic geometry-leak audit + leak-free noise sweep;
  leak confirmed and boundary localized (0204); no benchmark freeze
- **Date:** 2026-12-15
- **Related:** RFC 0047, RFC 0048, ADR 0079, ADR 0080, ADR 0081,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-noisy-report-precision.md), experiment 0204

## Context

The 0203 noisy report-precision observation includes the scout's own 6 state
features (including x/y) plus rays, noisy target x/y, and tick. Reports fire
when the scout is within the fixed report range 30 of the target, so scout
position + tick can reconstruct target position and bypass the noisy target
position channel. A pilot noise sweep on the 0203 full view was flat from noise
0.25 through 7.0 at the same net score.

## Decision

Add a diagnostic sweep for `world.drone.noisy-report-precision.v1` (no change
to the canonical world, step, or report/precision contract) with three
observation views:

- `full` (25 features): the 0203 observation;
- `scout_only` (23 features): full view without noisy target x/y;
- `leak_free` (3 features): noisy target x/width, y/height, tick/max_steps.

Sweep noise bounds `0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 7.0, 8.0, 9.0, 10.0, 12.0`,
retraining a cost-aware MLP reporter per view/noise (40 teacher episodes,
threshold 0.20). Audit the three views at noise 10.0; use noise 1.0 as the
low-noise reference. No change is made to 0203's recorded result.

## Consequences

- Geometry leak confirmed at noise 10.0: full view and scout_only both score
  net 8.3126 / success 1.00 / cost 2.10 / state reports 0.55; leak-free scores
  net 7.1115 / success 0.90 / cost 2.30 / state reports 0.65 (always-state
  7.4126, oracle 8.4126).
- Leak-free sweep: net 8.1126 at noise 0.0–1.0, 8.0126 at 2.0, 7.9126 at
  3.0–5.0, 7.5121 at 7.0–9.0, 7.1115 at 10.0, and 6.9112 at 12.0; success falls
  from 1.00 to 0.85. The cost advantage over always-state disappears between
  noise 9.0 and 10.0 in this grid.
- All twelve gates pass; replay exact; hidden at reset 20/20; 25.8 s.
- The 0203 task card and ADR are amended with the geometry-leak caveat; 0203's
  numbers remain as recorded.
- Plateaus reflect finite seeds and thresholded MLP decisions; not a general
  sensing-noise law.
- No benchmark freeze.

## Alternatives

- **Rewrite 0203 to remove the leak silently.** Rejected: experiments are
  historical records; a separate diagnostic preserves the audit trail.
- **Add only the leak-free sweep without the scout_only control.** Rejected:
  the scout_only control is what demonstrates target-position reconstruction
  rather than noisy-target reliance.
- **Freeze a benchmark now.** Rejected: one start set, noise grid, threshold,
  speed, delay, and cost pair; no expected-summary/runner surface.
