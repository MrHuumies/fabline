# Experiment 0193 — Fast moving-target delay regime

- **Status:** complete (positive delay-sensitivity regime; no benchmark freeze)
- **Date:** 2026-12-12
- **Type:** world #2 / moving-target delay sensitivity scope test
- **Task:** `world.drone.moving-report.v1` (fast regime)
- **Code:** `src/fabline/harness/drone_moving_delay_regime.py`
- **CLI:** `python -m fabline drone-moving-delay-regime`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0078, experiments 0190–0192

## Result in one paragraph

**A faster target and a shorter horizon make delay matter.** At target speed
1.8 units/s and 600 steps, lead success falls **1.00 → 0.95 → 0.60 → 0.45**
across delays 0, 30, 60, and 90, with score **10.2707 → 4.7159** and final
distance **0.91 → 8.67**. The naive receiver stays at **0.00** at every delay.
All nine gates pass, including monotone degradation, a 0.55 drop, one report,
and exact replay. This is a scope condition on the existing moving-report task,
not a new mechanic: the delay consumes the interception budget. No benchmark
freeze.

## Method

- Task config from 0190 with velocity `(1.8, 0)` and `max_steps=600`.
- Delays: 0, 30, 60, 90 steps.
- Lead receiver: motion prediction with reflected bounds, velocity feedforward,
  and drag compensation.
- Naive receiver: reported point only.
- Evaluation: seeds 110150–110169, one episode per seed per delay.
- Replay: maximum delay (90) recorded and hashed.

## Formal results

| Delay | Lead score | Lead success | Lead steps | Lead distance | Naive success |
|---:|---:|---:|---:|---:|---:|
| 0 | 10.2707 | 1.00 | 416.9 | 0.91 | 0.00 |
| 30 | 9.7656 | 0.95 | 426.4 | 1.64 | 0.00 |
| 60 | 6.2307 | 0.60 | 490.2 | 6.58 | 0.00 |
| 90 | 4.7159 | 0.45 | 518.3 | 8.67 | 0.00 |

Replay: seed 110150, delay 90, 419 actions, hash
`6b6c1f94852ed3342d6bd079494ae243370fc9a82bad0c249e0ffb449b975607`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 delay-0 control | lead at 0 ≥0.80 | **pass**, 1.00 |
| H2 operational delay | lead at 30 ≥0.80 | **pass**, 0.95 |
| H3 delay degradation | lead at 90 ≤0.60 | **pass**, 0.45 |
| H4 monotone lead | non-increasing | **pass**, 1.00→0.95→0.60→0.45 |
| H5 drop | lead(0) − lead(90) ≥0.30 | **pass**, 0.55 |
| H6 naive | ≤0.20 at every delay | **pass**, 0.00 |
| H7 one report | exactly 1 per episode | **pass**, 1.0 |
| H8 replay/hash | exact | **pass** |
| H9 cost | delays/seeds/steps/reports reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Delay now matters.** Unlike 0192, the fast regime leaves no slack: a stale
  or late start misses the interception window.
- **The lead degrades monotonically.** 1.00 at 0, 0.95 at 30, 0.60 at 60, 0.45
  at 90. The 30-step point is still operational; longer delays lose half the
  seeds.
- **The naive receiver never recovers.** Position-only control fails at every
  delay; the motion model is necessary.
- **This is a scope condition, not a new mechanic.** Same task, target path, and
  controller; only speed and horizon change.
- **No benchmark freeze.**

## Next

1. Learned receiver at 60/90-step delays is 0194: DAgger 0.80/0.50 vs lead
   0.60/0.45; H1 mis-specified, so mixed formally.
2. A bouncing/turning path to test prediction at a turning point.
3. Learned reporter with cost.
4. Do not tune speed, horizon, delays, controller gains, radius, seeds, or task
   on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-report.md`](../../tasks/drone-moving-report.md)
- Raw results: `results/drone-moving-delay-regime/` (ignored)
