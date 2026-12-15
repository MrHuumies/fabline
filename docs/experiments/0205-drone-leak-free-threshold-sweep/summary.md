# Experiment 0205 — Leak-free report-precision threshold sweep and calibration

- **Status:** complete (positive threshold-tradeoff diagnostic + mixed
  validation-calibration audit; all gates pass; no benchmark freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / leak-free threshold sweep + validation-calibration audit
- **Task:** `world.drone.noisy-report-precision.v1` (leak-free 3-feature view)
- **Code:** `src/fabline/harness/drone_report_precision_threshold_sweep.py`
- **CLI:** `python -m fabline drone-noisy-report-precision-threshold-sweep`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, RFC 0048, ADR 0079, ADR 0080, ADR 0081, ADR 0082,
  ADR 0083, experiments 0195–0204

## Result in one paragraph

**No single decision threshold works across sensing noise, and small-set
validation calibration is unstable.** On the leak-free 3-feature view, at
noise 0 threshold 0.3 matches oracle (**8.4126 / 1.00 / cost 2.00**) while
threshold 0.05 is over-cautious (7.9126); at noise 12 threshold 0.05 keeps an
advantage (**7.5121 / 0.95**) over always-state 7.4126 while threshold 0.3
drops to 7.0112 / 0.85. Fixed threshold 0.20 loses to always-state at noise 10
(7.1115 < 7.4126). Validation calibration on 16 seeds picks high thresholds
that help noise 0 but lose **0.70 net** at noise 1–2; at noise 10–12 it picks
0.05 and gains +0.40/+0.60 over fixed 0.20. All twelve gates pass; replay
exact; no benchmark freeze.

## Method

- Task-layer contract is `world.drone.noisy-report-precision.v1` with the
  leak-free reporter view from 0204: 3 features = noisy target x/width,
  y/height, tick/max_steps. No scout state and no target velocity.
- Bouncing target: speed 0.6, delay 30, 800 steps, `kp=1.0`, starts
  `{60, 96, 98, 99}` by `seed % 4`; position cost 1 vs state cost 3; one report
  at first visibility; oracle uses state iff true vx < 0.
- Noise bounds: `0.0, 1.0, 2.0, 5.0, 7.0, 10.0, 12.0`.
- Threshold grid: `0.05, 0.1, 0.2, 0.3, 0.5, 0.7`.
- For each noise, train one `StandardScaler` + `MLPClassifier(hidden=(64, 64),
  max_iter=300, random_state=0)` on 40 teacher episodes (seeds 31000–31039;
  20 state, 20 position). Action is state iff predicted post-bounce probability
  ≥ threshold.
- Evaluate every threshold on 16 validation seeds (32000–32015) and test seeds
  (110150–110169). Validation calibration chooses the threshold maximizing
  validation mean net score; ties break to the highest threshold.
- Baselines: oracle, always-state, always-position.
- Replay: calibrated leak-free reporter at noise 12.0 (selected threshold 0.05),
  seed 110150.

## Formal results

### Baselines

| Policy | Net score | Success | Cost | State reports |
|---|---:|---:|---:|---:|
| oracle | 8.4126 | 1.00 | 2.00 | 0.50 |
| always-state | 7.4126 | 1.00 | 3.00 | 1.00 |
| always-position | 4.4080 | 0.50 | 1.00 | 0.00 |

### Test net score by noise and threshold

| Noise | t=0.05 | t=0.1 | t=0.2 | t=0.3 | t=0.5 | t=0.7 |
|---:|---:|---:|---:|---:|---:|---:|
| 0.0 | 7.9126 | 8.0126 | 8.1126 | **8.4126** | **8.4126** | **8.4126** |
| 1.0 | 7.9126 | 7.9126 | **8.1126** | **8.1126** | 7.7123 | 7.4119 |
| 2.0 | 7.9126 | 7.9126 | **8.0126** | **8.0126** | 7.3119 | 7.3119 |
| 5.0 | 7.9126 | 7.9126 | 7.9126 | **8.0126** | 6.8111 | 6.1102 |
| 7.0 | **7.9126** | 7.5121 | 7.5121 | 7.6121 | 6.9111 | 6.2102 |
| 10.0 | **7.5121** | **7.5121** | 7.1115 | 6.9112 | 6.6108 | 6.2102 |
| 12.0 | **7.5121** | **7.5121** | 6.9112 | 7.0112 | 6.6108 | 6.2102 |

### Validation-calibrated thresholds

| Noise | Selected t | Test net | Success | Cost | State reports |
|---:|---:|---:|---:|---:|---:|
| 0.0 | 0.70 | 8.4126 | 1.00 | 2.00 | 0.50 |
| 1.0 | 0.70 | 7.4119 | 0.90 | 2.00 | 0.50 |
| 2.0 | 0.70 | 7.3119 | 0.90 | 2.10 | 0.55 |
| 5.0 | 0.50 | 6.8111 | 0.85 | 2.10 | 0.55 |
| 7.0 | 0.20 | 7.5121 | 0.95 | 2.40 | 0.70 |
| 10.0 | 0.05 | 7.5121 | 0.95 | 2.40 | 0.70 |
| 12.0 | 0.05 | 7.5121 | 0.95 | 2.40 | 0.70 |

Rows: 40 teacher samples (20 state labels, 20 position labels), 7 noise models,
6 thresholds, 16 validation seeds; 89.5 s; hidden at reset 20/20. Replay: seed
110150, noise 12.0, threshold 0.05, 348 actions, hash
`6fcd095422d0f1c477815942bb73087b932ca780d87bda40d48bc0f68267221f`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 oracle success | ≥0.80 | **pass**, 1.00 |
| H2 always-state success | ≥0.80 | **pass**, 1.00 |
| H3 always-position fails | ≤0.60 | **pass**, 0.50 |
| H4 low-noise oracle recovery | noise 0, t=0.3 net ≥ oracle −0.05, success ≥0.90 | **pass**, 8.4126 / 1.00 |
| H5 high-noise low-threshold advantage | noise 10/12, t=0.05 net ≥ state +0.05, success ≥0.90 | **pass**, 7.5121 / 0.95 |
| H6 no single threshold spans ends | noise 0: t=0.3 ≥ t=0.05 +0.40; noise 12: t=0.05 ≥ t=0.3 +0.40 | **pass**, +0.50 / +0.50 |
| H7 calibration high-noise gain | noise 10/12, calibrated ≥ fixed-0.20 +0.25, success ≥0.90 | **pass**, +0.40 / +0.60 |
| H8 calibration low-noise loss | noise 1/2, calibrated ≤ fixed-0.20 −0.25 | **pass**, −0.70 / −0.70 |
| H9 one report | exactly 1 per episode for every group | **pass** |
| H10 hidden at reset | 100% | **pass**, 20/20 |
| H11 replay/hash | exact | **pass** |
| H12 cost | rows/seconds/validation reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Threshold has a real noise-dependent tradeoff.** High threshold 0.3 matches
  oracle at noise 0 but fails below always-state at noise 10–12; low threshold
  0.05 preserves a small advantage at noise 10–12 but wastes cost at low noise
  (net 7.91 at noise 0).
- **Fixed 0.20 is over-cautious low and under-confident high.** It sends 0.65
  state reports at noise 0 (cost 2.30 vs oracle 2.00) and misses post-bounce
  cases at noise 10–12.
- **16-seed validation calibration is mixed.** It fixes noise 0 and high noise
  (10–12) but loses 0.70 net and 10 points of success at noise 1–2 because
  validation ties select 0.70; at noise 5 it selects 0.50 and drops to 6.81.
- **Threshold selection is not a robust method at this validation size.** A
  larger validation set, probability calibration, or noise-conditioned policy
  is required before claiming an adaptive reporter.
- **One start set, threshold grid, validation split, speed, delay, and cost
  pair.** Not a general sensing-noise law or benchmark.
- **No benchmark freeze.**

## Next

1. Validation-size scaling + full-cutoff calibration is 0206: N=256 never
   loses to fixed 0.20, gains +0.40/+0.80 at noise 10/12, and averages 8.0345.
2. Probability calibration / cost-aware posterior decision to close the
   mid-noise cost gap; history-based reporter or cost-ratio sweep.
3. Phase-aware observation or turning-point sweep.
4. Do not tune thresholds, noise bounds, validation seeds, tie-break, costs,
   starts, speed, delay, classifier size, teacher episodes, observation view,
   controller gains, seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-noisy-report-precision.md`](../../tasks/drone-noisy-report-precision.md)
- Raw results: `results/drone-noisy-report-precision-threshold-sweep/` (ignored)
