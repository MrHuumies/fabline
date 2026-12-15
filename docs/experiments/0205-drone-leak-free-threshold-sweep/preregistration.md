# Experiment 0205 — Leak-free report-precision threshold sweep and calibration

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / leak-free threshold sweep + validation-calibration audit
- **Task:** `world.drone.noisy-report-precision.v1` (leak-free 3-feature view)
- **Code:** `src/fabline/harness/drone_report_precision_threshold_sweep.py`
- **CLI:** `python -m fabline drone-noisy-report-precision-threshold-sweep`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, RFC 0048, ADR 0079, ADR 0080, ADR 0081, ADR 0082,
  experiments 0195–0204

## Question

On the leak-free 3-feature reporter view (noisy target x/y + tick, no scout
geometry), does one decision threshold work across sensing noise? Fixed
threshold 0.20 is over-cautious at low noise (net 8.11 vs oracle 8.41) and
under-confident at high noise (net 7.11 vs always-state 7.41 at noise 10). Can
validation-selected thresholds fix this, or does a single fixed threshold have
an unavoidable low-noise/high-noise tradeoff?

## Pilot (disclosed)

Evaluation seeds 110150–110169; 40 teacher episodes 31000–31039; 16 validation
seeds 32000–32015. Baselines independent of noise/threshold: oracle 8.4126 /
success 1.00; always-state 7.4126 / 1.00; always-position 4.4080 / 0.50.

| Noise | t=0.05 net | t=0.20 net | t=0.30 net | t=0.70 net | val-16 selected t | calibrated net / succ |
|---:|---:|---:|---:|---:|---:|---:|
| 0.0 | 7.913 | 8.113 | **8.413** | **8.413** | 0.70 | 8.413 / 1.00 |
| 1.0 | 7.913 | **8.113** | **8.113** | 7.412 | 0.70 | 7.412 / 0.90 |
| 2.0 | 7.913 | **8.013** | **8.013** | 7.312 | 0.70 | 7.312 / 0.90 |
| 5.0 | 7.913 | 7.913 | **8.013** | 6.110 | 0.50 | 6.811 / 0.85 |
| 7.0 | **7.913** | 7.512 | 7.612 | 6.210 | 0.20 | 7.512 / 0.95 |
| 10.0 | **7.512** | 7.112 | 6.911 | 6.210 | 0.05 | 7.512 / 0.95 |
| 12.0 | **7.512** | 6.911 | 7.011 | 6.210 | 0.05 | 7.512 / 0.95 |

Tie-break for validation is the highest threshold within 1e-9, favoring fewer
state reports on ties. Pilot threshold 0.3 matches oracle at noise 0; threshold
0.05 keeps an advantage over always-state at noise 10–12; validation
calibration helps high noise but loses 0.70 net at noise 1–2.

## Method

- Task-layer contract is `world.drone.noisy-report-precision.v1` with the
  leak-free reporter observation from 0204: 3 features = noisy target
  x/width, y/height, tick/max_steps (no scout state, no target velocity).
- Bouncing target: speed 0.6, delay 30, 800 steps, `kp=1.0`, starts
  `{60, 96, 98, 99}` by `seed % 4`; position cost 1 vs state cost 3; one report
  at first visibility; oracle uses state iff true vx < 0.
- Noise bounds: `0.0, 1.0, 2.0, 5.0, 7.0, 10.0, 12.0`.
- Threshold grid: `0.05, 0.1, 0.2, 0.3, 0.5, 0.7`.
- For each noise, train one `StandardScaler` + `MLPClassifier(64, 64,
  max_iter=300, random_state=0)` on 40 teacher episodes (seeds 31000–31039),
  then evaluate every threshold on validation seeds (32000–32015) and test
  seeds (110150–110169). Decision: state iff predicted post-bounce probability
  ≥ threshold.
- Validation calibration: choose the threshold maximizing validation mean net
  score; ties broken by highest threshold. Report its test score honestly.
- Baselines: oracle, always-state, always-position.
- Replay: calibrated leak-free reporter at noise 12.0, seed 110150.

## Gates

| Gate | Threshold |
|---|---|
| H1 oracle success | ≥0.80 |
| H2 always-state success | ≥0.80 |
| H3 always-position fails | ≤0.60 |
| H4 low-noise oracle recovery | at noise 0, t=0.3 net ≥ oracle −0.05 and success ≥0.90 |
| H5 high-noise low-threshold advantage | at noise 10 and 12, t=0.05 net ≥ always-state +0.05 and success ≥0.90 |
| H6 no single threshold spans ends | noise 0: t=0.3 ≥ t=0.05 +0.40; noise 12: t=0.05 ≥ t=0.3 +0.40 |
| H7 calibration high-noise gain | at noise 10 and 12, calibrated net ≥ fixed-0.20 +0.25 and success ≥0.90 |
| H8 calibration low-noise loss | at noise 1 and 2, calibrated net ≤ fixed-0.20 −0.25 |
| H9 one report | exactly 1 per episode for every evaluated group |
| H10 hidden at reset | 100% of episodes |
| H11 replay/hash | exact |
| H12 cost | rows/seconds/validation reported |

## Freeze rule

- All gates pass: threshold tradeoff and mixed validation-calibration result
  confirmed; no benchmark freeze.
- H1–H3 fail: task/baseline structure changed; stop.
- H4–H6 fail: threshold tradeoff not reproduced; report honestly, do not tune.
- H7–H8 fail: validation calibration result differs; report the grid and
  calibration outcomes as observed.
- H9–H12 fail: reporting/determinism issue; fix before interpreting.
- Do not tune noise bounds, thresholds, validation split, tie-break, costs,
  starts, speed, delay, classifier size, teacher episodes, observation view,
  controller gains, seeds, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim a calibrated threshold is a robust method if validation is unstable.
- Change 0203/0204 recorded results.
- Mix drone and factory scores.
