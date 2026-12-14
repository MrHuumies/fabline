# Task card — drone moving-target delayed report

- **Task ID:** `world.drone.moving-report.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0190); learned receiver positive and saturated
  (0191: BC 1.00, DAgger 1.00); no benchmark freeze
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
| receiver BC | MLP cloned from the lead teacher |
| receiver DAgger | MLP trained on two DAgger rounds |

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

## Results — 0191 (learned receiver)

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| teacher | 10.2704 | 1.00 | 0.00 | 926.0 | 0.96 | 1 |
| receiver BC | 10.2704 | 1.00 | 0.00 | 926.0 | 0.96 | 1 |
| receiver DAgger | 10.2704 | 1.00 | 0.00 | 926.0 | 0.96 | 1 |

Rows: 18,520 teacher / 55,560 after two DAgger rounds; 186.1 s.

## Gates — 0191

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | pass, 1.00 |
| H2 BC success | BC ≥0.80 | pass, 1.00 |
| H3 DAgger success | DAgger ≥0.80 | pass, 1.00 |
| H4 near teacher score | DAgger ≥0.90 × teacher | pass, 1.00× |
| H5 one report | exactly 1 per episode | pass, 1.0 |
| H6 replay/hash | exact | pass |
| H7 cost | rows/seconds reported | pass |

BC saturates; this is a positive baseline, not a challenge.

## Delay sweep — 0192

Lead success is 1.00 and naive success is 0.00 at delays 0, 15, 30, 45, 60, and
90; lead steps/score are identical throughout. Exact motion compensation makes
the delay irrelevant, so this task tests motion prediction, not delay
sensitivity.

## Fast regime — 0193

At target velocity `(1.8, 0)` and `max_steps=600`, delay matters: lead success
falls 1.00 → 0.95 → 0.60 → 0.45 at delays 0/30/60/90, while naive stays 0.00.
The 30-step point is operational; 60/90 steps lose half or more of the seeds.
This is a scope condition, not a new mechanic.

## Learned long-delay receiver — 0194

A receiver trained at delay 90 and evaluated at delays 60/90:

| Delay | Teacher | BC | DAgger | Naive |
|---:|---:|---:|---:|---:|
| 60 | 0.60 | 0.45 | **0.80** | 0.00 |
| 90 | 0.45 | 0.30 | **0.50** | 0.00 |

DAgger beats the scripted lead at both delays; BC is below the lead. H1 in the
pre-registration was mis-specified (it required teacher delay-60 ≥0.80; the
actual reference is 0.60), so the experiment is mixed, not a formal pass. No
gate was changed after the fact.

## Known pitfalls

- **Tight success margin.** Final distance 0.96 against radius 1.0; a different
  controller gain or path can flip it.
- **Lead and immediate tie.** Exact delay compensation makes 30 steps of delay
  cost nothing at this speed; the task tests motion prediction more than delay
  sensitivity.
- **Constant velocity only.** No acceleration, turning, patrol, or occlusion.
- **The lead receiver is scripted; the learned receiver saturates.** BC 1.00 on
  the 31-feature observation; DAgger adds nothing.
- **The target moves through the plane bounds and reflects.** Prediction must
  reflect too.
- **The delay sweep is flat in the standard regime.** Lead 1.00 and naive 0.00
  at delays 0–90; exact compensation makes the delay irrelevant. Use the fast
  regime (velocity 1.8, 600 steps) for delay sensitivity; lead falls to 0.45 at
  delay 90.
- Not a benchmark; do not mix with factory scores.
- Do not tune target start/velocity, delay, controller gains, radius, seeds,
  MLP size, DAgger budget, or task on test.

## Next

1. A corrected-gate long-delay pre-registration if a formal pass is needed.
2. A bouncing or turning target path.
3. Learned reporter with a report cost.

## Version

`world.drone.moving-report.v1` / 0.1.0. Not a frozen benchmark.
