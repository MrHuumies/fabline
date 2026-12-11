# Task card — drone moving-target delayed report

- **Task ID:** `world.drone.moving-report.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0190); scripted lead/naive receivers; no
  learned receiver; no benchmark freeze
- **World:** `drone` world #2 (2D point-mass, optional moving targets)
- **Owner:** FABLINE
- **Date:** 2026-12-11
- **RFC:** [`0048-drone-moving-targets.md`](../rfcs/0048-drone-moving-targets.md),
  [`0047-drone-report-channel.md`](../rfcs/0047-drone-report-channel.md)
- **ADR:** [`0078-drone-moving-targets.md`](../decisions/0078-drone-moving-targets.md),
  [`0077-drone-noisy-partial-report.md`](../decisions/0077-drone-noisy-partial-report.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

A scout sees a moving target and sends one position report; delivery is delayed
by 30 steps. A receiver that goes to the reported point misses because the
target has moved. A receiver with a motion model predicts the current target and
intercepts it.

## Contract

- 2 drones; 100×100 plane; dt 0.05; max 1,200 steps.
- Shared target starts `(62, 50)`, velocity `(0.8, 0)` units/s; constant for the
  episode, reflecting at the plane bounds.
- Scout index 0 sees the target within 30; sends one full `(x, y)` report.
- Report delivery delay: 30 steps (1.5 s); stale offset 1.2 units.
- Receiver observation: local rays + report payload; the blind has no target
  sensor.
- Lead receiver: predicts current target from report + send tick + known
  velocity; feedforward + drag compensation.
- Naive receiver: goes to the reported point; ignores motion.
- Success: both live drones within the shared target radius.
- Seeds: 110150–110169; one episode per seed.
- Report is task-layer content; target velocity is canonical state.

## Baselines

| Baseline | Rule |
|---|---|
| lead | motion-model prediction + velocity feedforward |
| naive | reported point, no motion model |
| immediate lead | lead with delay 0 |
| no report | static sweep policy |

## Results — 0190

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| **lead** | **10.2704** | **1.00** | **0.00** | **926.0** | **0.96** | **1** |
| naive | 0.1652 | 0.00 | 0.00 | 1200.0 | 15.84 | 1 |
| immediate lead | 10.2704 | 1.00 | 0.00 | 926.0 | 0.96 | 1 |
| no report | 0.1187 | 0.00 | 0.00 | 1200.0 | 22.41 | 0 |

## Gates

| Gate | Threshold | 0190 |
|---|---|---|
| H1 lead success | lead ≥0.80 | pass, 1.00 |
| H2 delay gap | lead ≥ naive +0.50 | pass, +1.00 |
| H3 naive not trivial | naive ≤0.20 | pass, 0.00 |
| H4 one report | exactly 1 per episode | pass, 1.0 |
| H5 delay positive | report_delay >0 | pass, 30 |
| H6 targets hidden at reset | 100% | pass, 1.00 |
| H7 target moves | displacement >0 | pass, 4.0 |
| H8 replay/hash | exact | pass |
| H9 cost | seeds/steps/rays/reports reported | pass |

## Known pitfalls

- **Tight success margin.** Final distance 0.96 against radius 1.0; a different
  controller gain or path can flip it.
- **Lead and immediate tie.** Exact delay compensation makes 30 steps of delay
  cost nothing at this speed; the task tests motion prediction more than delay
  sensitivity.
- **Constant velocity only.** No acceleration, turning, patrol, or occlusion.
- **The lead receiver is scripted.** A learned moving-target receiver is open.
- **The target moves through the plane bounds and reflects.** Prediction must
  reflect too.
- Not a benchmark; do not mix with factory scores.
- Do not tune target start/velocity, delay, controller gains, radius, seeds, or
  task on test.

## Next

1. Learned receiver for the moving-target report.
2. Delay sweep or a less predictable target path, under a new pre-registration.
3. Learned reporter with a report cost.

## Version

`world.drone.moving-report.v1` / 0.1.0. Not a frozen benchmark.
