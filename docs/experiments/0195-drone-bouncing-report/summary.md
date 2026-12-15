# Experiment 0195 — Bouncing-target delayed report

- **Status:** complete (positive turning-point task audit; no learned receiver;
  no benchmark freeze)
- **Date:** 2026-12-14
- **Type:** world #2 / turning-point delayed-report task audit
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_report.py`
- **CLI:** `python -m fabline drone-bouncing-report`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0078, ADR 0079, experiments 0190–0194

## Result in one paragraph

**The reported velocity is necessary after a bounce.** With target `(98, 50)`
moving at `0.6` and reflecting at the right boundary, a lead that uses the
report's velocity reaches **1.00 success / 10.4666 / 351.6 steps / 0.69 final
distance**. A stale receiver that assumes the initial velocity fails
(**0.00 / 0.4604 / 1.57**), as do naive (**0.00 / 0.3972 / 10.51**) and no
report (**0.00 / 0.3121 / 22.54**). The target is hidden at reset 20/20 and
bounces during every episode. All nine gates pass after a no-obstacle,
normalized-controller setup. No benchmark freeze.

## Method

- 2 drones; 100×100 plane; **no obstacles**; dt 0.05; max 800 steps.
- Shared target starts `(98, 50)`, velocity `(0.6, 0)`, reflecting at bounds.
- Scout index 0 sees the target within 30 and sends one report
  `(x, y, vx, vy, send_tick)`.
- Report delivery is delayed 30 steps; stale offset is 0.9 units.
- Lead receiver predicts with the reported velocity and reflected bounds,
  using normalized velocity feedforward + drag compensation and `kp=1.0`.
- Stale receiver uses the initial `(0.6, 0)` instead of the reported velocity;
  after the bounce it predicts the wrong direction.
- Naive receiver goes to the reported point; no-report receiver searches without
  a report.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions + report metadata reproduce the joint state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| **lead** | **10.4666** | **1.00** | **0.00** | **351.6** | **0.69** | **1** |
| stale | 0.4604 | 0.00 | 0.00 | 800.0 | 1.57 | 1 |
| naive | 0.3972 | 0.00 | 0.00 | 800.0 | 10.51 | 1 |
| no report | 0.3121 | 0.00 | 0.00 | 800.0 | 22.54 | 0 |

Targets hidden at reset: **20/20**. Target bounced in **20/20** lead/stale/naive
episodes. Replay: seed 110150, delay 30, 348 actions, hash
`6fcd095422d0f1c477815942bb73087b932ca780d87bda40d48bc0f68267221f`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 lead success | lead ≥0.80 | **pass**, 1.00 |
| H2 stale fails | stale ≤0.20 | **pass**, 0.00 |
| H3 velocity gap | lead ≥ stale +0.50 | **pass**, +1.00 |
| H4 naive fails | naive ≤0.20 | **pass**, 0.00 |
| H5 one report | exactly 1 per reported episode | **pass**, 1.0 |
| H6 targets hidden at reset | 100% | **pass**, 1.00 |
| H7 target bounces | target moving left at end | **pass**, 1.00 |
| H8 replay/hash | exact | **pass** |
| H9 cost | seeds/steps/reports reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Velocity in the report matters.** Once the target has bounced, its position
  alone does not tell the receiver which way it is moving; the stale receiver
  trails by 1.57 units and fails.
- **The controller needed normalization.** The no-obstacle setup uses the
  thrust-normalized controller with `kp=1.0`; the static-target potential
  controller is too slow for a moving target.
- **No obstacles isolates the turn.** Removing the gap wall makes the test about
  report velocity and reflection, not wall navigation.
- **The lead still has a small tracking lag** (0.69 final distance), but it
  intercepts in 351.6 steps.
- **One speed, one bounce, one delay.** Not a general turning-point result.
- **No benchmark freeze.**

## Next

1. Learned receiver for the bouncing-target report is 0196: BC 1.00, slightly
   faster than the teacher; saturated.
2. A turning-point or target-speed sweep, under a new pre-registration.
3. A learned reporter with a report cost.
4. Do not tune target start/velocity, delay, bounds, controller gains, radius,
   seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-bouncing-report.md`](../../tasks/drone-bouncing-report.md)
- Raw results: `results/drone-bouncing-report/` (ignored)
