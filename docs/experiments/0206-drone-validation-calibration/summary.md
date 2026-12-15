# Experiment 0206 — Validation-size scaling and cutoff calibration

- **Status:** complete (positive validation-size + full-cutoff calibration; all
  gates pass; no benchmark freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / leak-free validation-size + cutoff-calibration audit
- **Task:** `world.drone.noisy-report-precision.v1` (leak-free 3-feature view)
- **Code:** `src/fabline/harness/drone_report_precision_validation_calibration.py`
- **CLI:** `python -m fabline drone-noisy-report-precision-validation-calibration`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, RFC 0048, ADR 0079–0084, experiments 0195–0205

## Result in one paragraph

**A 256-seed validation block plus full-cutoff selection fixes the 0205
calibration instability.** On fresh test seeds 120150–120169, full-cutoff
N=256 chooses threshold 0.671 at noise 0 and matches oracle (**8.4059 / 1.00 /
cost 2.00**); it never scores below fixed threshold 0.20 at any noise, gains
**+0.40 at noise 10** and **+0.80 at noise 12** over fixed 0.20, and raises
average net from 7.8342 to **8.0345**. Its worst-noise net is **7.9059**, vs
7.1048 for N=16 (+0.80). Coarse-grid N=256 is stable but caps at 7.5054 at
noise 12, so continuous cutoff selection matters (+0.40). All twelve gates
pass; replay exact; no benchmark freeze.

## Method

- Task-layer contract is `world.drone.noisy-report-precision.v1` with the
  leak-free 3-feature view from 0204: noisy target x/width, y/height,
  tick/max_steps. No scout state and no target velocity.
- Bouncing target speed 0.6, delay 30, 800 steps, `kp=1.0`, starts
  `{60, 96, 98, 99}` by `seed % 4`; position cost 1 vs state cost 3; one report
  at first visibility; oracle uses state iff true vx < 0.
- Fresh test seeds 120150–120169; validation pool 32000–32255 (256 seeds) used
  as nested prefixes 16/64/256; training seeds 31000–31039 (40 teacher
  episodes).
- Noise bounds: `0.0, 1.0, 2.0, 5.0, 7.0, 10.0, 12.0`.
- Threshold grid: `0.05, 0.1, 0.2, 0.3, 0.5, 0.7`; fixed reference 0.20.
- Model per noise: `StandardScaler` + `MLPClassifier(hidden=(64, 64),
  max_iter=300, random_state=0)`. Action is state iff predicted post-bounce
  probability ≥ threshold.
- Selection modes maximize validation mean net, breaking exact ties to the
  highest threshold:
  - `grid`: only the six grid thresholds;
  - `full_cutoff`: all midpoints between unique validation probabilities
    (plus 0.0 and 1.0).
- Cached evaluation: per seed, cache the report-time leak-free feature and the
  deterministic outcomes under always-state and always-position. The scout and
  target trajectories do not depend on report precision, so any threshold's
  test result is exactly the mixture of those cached outcomes.
- Baselines: oracle, always-state, always-position on test seeds.
- Replay: full-cutoff N=256 threshold at noise 12.0 (0.0204), seed 120150.

## Formal results

### Baselines

| Policy | Net score | Success | Cost | State reports |
|---|---:|---:|---:|---:|
| oracle | 8.4059 | 1.00 | 2.00 | 0.50 |
| always-state | 7.4059 | 1.00 | 3.00 | 1.00 |
| always-position | 4.4017 | 0.50 | 1.00 | 0.00 |

### Test net score by noise and method

| Noise | fixed 0.20 | grid N=16 | grid N=64 | grid N=256 | full N=16 | full N=64 | full N=256 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.0 | 8.2059 | 8.4059 | 8.4059 | 8.4059 | 8.4059 | 8.4059 | **8.4059** |
| 1.0 | 8.1059 | 8.3059 | 8.1059 | 8.1059 | 8.2059 | 8.1059 | **8.1059** |
| 2.0 | 8.1059 | 8.2059 | 8.1059 | 8.1059 | 8.1059 | 8.1059 | **8.1059** |
| 5.0 | 7.9059 | 7.5054 | 7.9059 | 7.9059 | 7.1048 | 7.9059 | **7.9059** |
| 7.0 | 7.9059 | 7.9059 | 7.9059 | 7.9059 | 7.9059 | 7.5054 | **7.9059** |
| 10.0 | 7.5054 | 7.9059 | 7.9059 | 7.9059 | 7.9059 | 7.9059 | **7.9059** |
| 12.0 | 7.1048 | 7.5054 | 7.5054 | 7.5054 | 7.9059 | 7.9059 | **7.9059** |

### Large-validation full-cutoff detail

| Noise | Selected threshold | Validation net | Test net | Success | Cost | State reports |
|---:|---:|---:|---:|---:|---:|---:|
| 0.0 | 0.6714 | 8.4125 | 8.4059 | 1.00 | 2.00 | 0.50 |
| 1.0 | 0.2483 | 8.0531 | 8.1059 | 1.00 | 2.30 | 0.65 |
| 2.0 | 0.2513 | 7.9750 | 8.1059 | 1.00 | 2.30 | 0.65 |
| 5.0 | 0.2460 | 7.9203 | 7.9059 | 1.00 | 2.50 | 0.75 |
| 7.0 | 0.1833 | 7.9203 | 7.9059 | 1.00 | 2.50 | 0.75 |
| 10.0 | 0.0354 | 7.9203 | 7.9059 | 1.00 | 2.50 | 0.75 |
| 12.0 | 0.0204 | 7.9203 | 7.9059 | 1.00 | 2.50 | 0.75 |

Rows: 40 teacher samples (20 state labels, 20 position labels), 7 noise
models, 2 selection modes, 3 validation sizes, 256 validation seeds; 44.4 s;
hidden at reset 20/20. Replay: seed 120150, noise 12.0, threshold 0.0204, 373
actions, hash
`84ceab66f4528796a73e489d24f5f8339aa16247d7eb8b57ea1e4773b6e5623c`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 oracle success | ≥0.80 | **pass**, 1.00 |
| H2 always-state success | ≥0.80 | **pass**, 1.00 |
| H3 always-position fails | ≤0.60 | **pass**, 0.50 |
| H4 large calibration no regression | N=256 full ≥ fixed at every noise | **pass**, 7/7 |
| H5 large calibration high-noise gain | noise 10/12 ≥ fixed +0.25 | **pass**, +0.40 / +0.80 |
| H6 large calibration average gain | mean ≥ fixed +0.10 | **pass**, +0.20 |
| H7 low-noise oracle | noise 0 ≥ oracle −0.05, success ≥0.90 | **pass**, exact |
| H8 large-validation stability | min-noise N=256 ≥ N=16 +0.20 | **pass**, +0.80 |
| H9 one report | exactly 1 per cached episode row | **pass** |
| H10 hidden at reset | 100% | **pass**, 20/20 |
| H11 replay/hash | exact | **pass** |
| H12 cost | rows/seconds/validation reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Validation size matters.** N=16 full-cutoff drops to 7.1048 at noise 5;
  N=64 drops to 7.5054 at noise 7; N=256 never drops at any noise. Worst-noise
  net improves by +0.80 from N=16 to N=256.
- **Full-cutoff selection fixes the coarse-grid cap.** Coarse-grid N=256 stops
  at 7.5054 at noise 12; full cutoff selects 0.0204 and reaches 7.9059 (+0.40).
- **N=256 full-cutoff never regresses vs fixed 0.20.** It matches fixed at
  noise 1–7 (and beats it at 0, 10, 12), with average net +0.20.
- **Mid-noise calibration still leaves cost on the table.** At noise 1–7 the
  chosen threshold sends 0.65–0.75 state reports (cost 2.3–2.5 vs oracle 2.0),
  leaving 0.30–0.50 net below oracle at noise 1–5.
- **Fresh test seeds.** This run uses 120150–120169, not the 0205 test block.
- **One start set, noise grid, model, and cost pair.** Not a general
  calibration law or benchmark.
- **No benchmark freeze.**

## Next

1. Probability calibration or cost-aware posterior decision to close the
   mid-noise cost gap (cost 2.3–2.5 vs oracle 2.0).
2. History-based reporter (frame stack / GRU), cost-ratio sweep, phase-aware
   observation, or turning-point sweep on the leak-free view.
3. Do not tune noise bounds, thresholds, validation seeds/sizes, tie-break,
   costs, starts, speed, delay, classifier size, teacher episodes, observation
   view, controller gains, test seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-noisy-report-precision.md`](../../tasks/drone-noisy-report-precision.md)
- Raw results: `results/drone-noisy-report-precision-validation-calibration/` (ignored)
