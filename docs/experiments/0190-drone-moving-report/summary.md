# Experiment 0190 — Moving-target delayed report

- **Status:** complete (positive moving-target delayed-report task audit; no
  learned receiver; no benchmark freeze)
- **Date:** 2026-12-11
- **Type:** world #2 / moving-target delayed communication task audit
- **Task:** `world.drone.moving-report.v1`
- **Code:** `src/fabline/harness/drone_moving_report.py`
- **CLI:** `python -m fabline drone-moving-report`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, RFC 0048, ADR 0077, ADR 0078, experiments 0187–0189

## Result in one paragraph

**A motion model makes the delayed report useful; a stale-point receiver
fails.** The target moves at `0.8` units/s and the report is delivered 30 steps
(1.5 s) late, so the reported point is 1.2 units behind the target at delivery.
The lead receiver predicts the current target and reaches **1.00 success /
10.2704 / 926.0 steps / 0.96 final distance**. The naive receiver goes to the
reported point and scores **0.00 / 0.1652 / 1200 steps / 15.84**. No report
fails (**0.00 / 0.1187 / 22.41**), and the immediate lead control also reaches
1.00. All nine gates pass. The success margin is tight (0.96 vs radius 1.0), and
the lead and immediate runs tie because the motion model compensates the delay
exactly. No benchmark freeze.

## Method

- 2 drones; 100×100 plane; dt 0.05; max 1,200 steps.
- Shared target starts at `(62, 50)`, velocity `(0.8, 0)` units/s; it stays in
  bounds through the episode.
- Target velocities are an optional canonical field; static tasks omit it and
  keep their previous state hashes.
- Scout index 0 sees the target within 30 and reports `(x, y)` once.
- Report delivery is delayed by 30 steps; stale offset is 1.2 units.
- Lead receiver predicts the current target from report, send tick, and known
  velocity; it uses velocity feedforward and drag compensation. The prediction
  reflects at the plane bounds.
- Naive receiver goes to the reported point and ignores target motion.
- No-report receiver follows the static sweep policy.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions + report metadata reproduce the joint state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| **lead** | **10.2704** | **1.00** | **0.00** | **926.0** | **0.96** | **1** |
| naive | 0.1652 | 0.00 | 0.00 | 1200.0 | 15.84 | 1 |
| immediate lead | 10.2704 | 1.00 | 0.00 | 926.0 | 0.96 | 1 |
| no report | 0.1187 | 0.00 | 0.00 | 1200.0 | 22.41 | 0 |

Targets hidden at reset: **20/20**. Target displacement over 100 steps: **4.0**.
Replay: seed 110150, 926 actions, hash
`a1de6faf0e4667b8884a08cc72cd9e7b54dab0c370ecb05b1c3b2451baf78cf1`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 lead success | lead ≥0.80 | **pass**, 1.00 |
| H2 delay gap | lead ≥ naive +0.50 | **pass**, +1.00 |
| H3 naive not trivial | naive ≤0.20 | **pass**, 0.00 |
| H4 one report | exactly 1 per episode | **pass**, 1.0 |
| H5 delay positive | report_delay >0 | **pass**, 30 |
| H6 targets hidden at reset | 100% | **pass**, 1.00 |
| H7 target moves | displacement >0 | **pass**, 4.0 |
| H8 replay/hash | exact | **pass** |
| H9 cost | seeds/steps/rays/reports reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Delay is only meaningful with motion.** The static tasks treat a delayed
  exact x as exact; here the payload ages by 1.2 units.
- **A stale-point receiver fails.** The naive policy has the report but no
  motion model, so it goes to the wrong point and never recovers.
- **The lead receiver needs more than a target estimate.** The first pilot used
  the static potential controller; it lagged ~4.4 units and failed. Adding
  target-velocity feedforward and drag compensation fixed the tracking. This is
  a controller property, not a learned result.
- **Immediate lead ties.** With exact delay compensation, 30 steps of delay do
  not degrade success or steps at this speed. The task tests motion prediction
  more than delay sensitivity.
- **The success margin is tight.** Final distance 0.96 against a radius of 1.0;
  a different target path or controller gain could flip it.
- **One target path, one velocity, one delay.** Not a general delay/tracking
  result.
- **No benchmark freeze.**

## Next

1. Learned receiver for the moving-target report is 0191: BC 1.00, saturated.
2. Delay sweep is 0192: lead 1.00 and naive 0.00 at delays 0–90; flat, so the
   task tests motion prediction, not delay sensitivity.
3. A less predictable (bouncing/turning) target path, under a new
   pre-registration.
4. Learned reporter with cost.
4. Do not tune target start/velocity, delay, controller gains, radius, seeds, or
   task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-report.md`](../../tasks/drone-moving-report.md)
- Raw results: `results/drone-moving-report/` (ignored)
