# Experiment 0195 — Bouncing-target delayed report

- **Status:** preregistered
- **Date:** 2026-12-14
- **Type:** world #2 / turning-point delayed-report task audit
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_report.py`
- **CLI:** `python -m fabline drone-bouncing-report`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0078, ADR 0079, experiments 0190–0194

## Question

When the target bounces at a boundary before the report is sent, does a lead
that uses the report's target velocity succeed while a lead that assumes the
initial velocity fails? This tests a turning point, not just a straight line.

## Pilot (disclosed)

With target start `(98, 50)`, velocity `(0.6, 0)`, report delay 30 steps,
`max_steps=800`, no obstacles, controller `kp=1.0`, seeds 110150–110169:

| Policy | Success | Steps |
|---|---:|---:|
| lead (uses reported velocity) | 1.00 | 351.7 |
| stale (assumes initial velocity) | 0.00 | 800.0 |
| naive (reported point only) | 0.00 | 800.0 |
| no report | 0.00 | 800.0 |

Targets hidden at reset: 20/20. The target bounces at the right boundary and is
moving left when the scout reports. The formal block reuses the standard seeds
and this regime.

## Method

- 2 drones; 100×100 plane; no obstacles; dt 0.05; max 800 steps.
- Shared target starts `(98, 50)`, velocity `(0.6, 0)`, reflecting at bounds.
- Scout index 0 sees the target within 30 and sends one report
  `(x, y, vx, vy, send_tick)`.
- Report delivery is delayed 30 steps; stale offset is 0.9 units.
- Lead receiver predicts with the **reported velocity** and reflected bounds,
  using velocity feedforward + drag compensation and `kp=1.0`.
- Stale receiver uses the task's initial velocity `(0.6, 0)` instead of the
  reported velocity; after the bounce it predicts the wrong direction.
- Naive receiver goes to the reported point; no-report receiver searches without
  a report.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions + report metadata reproduce the joint state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 lead success | lead ≥0.80 |
| H2 stale fails | stale ≤0.20 |
| H3 velocity gap | lead ≥ stale +0.50 |
| H4 naive fails | naive ≤0.20 |
| H5 one report | exactly 1 per reported episode |
| H6 targets hidden at reset | 100% |
| H7 target bounces | target moving left at end |
| H8 replay/hash | exact |
| H9 cost | seeds/steps/reports reported |

## Freeze rule

- All gates pass: valid turning-point delayed-report task; no automatic
  benchmark freeze.
- H1 fails: lead does not recover after the bounce; revise the task.
- H2/H3 fail: reported velocity is not necessary in this regime.
- H4 fails: naive baseline too strong.
- H5–H9 fail: channel/reporting/determinism issue; fix before interpreting.
- Do not tune target start/velocity, delay, bounds, controller gains, radius,
  seeds, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim general turning-point or delay results.
- Add a learned receiver, reporter, noise, assignment, or collision here.
- Mix drone and factory scores.
