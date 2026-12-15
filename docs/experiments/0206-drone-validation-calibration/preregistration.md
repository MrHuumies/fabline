# Experiment 0206 — Validation-size scaling and cutoff calibration

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / leak-free validation-size + cutoff-calibration audit
- **Task:** `world.drone.noisy-report-precision.v1` (leak-free 3-feature view)
- **Code:** `src/fabline/harness/drone_report_precision_validation_calibration.py`
- **CLI:** `python -m fabline drone-noisy-report-precision-validation-calibration`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, RFC 0048, ADR 0079–0083, experiments 0195–0205

## Question

0205 found that 16-seed validation calibration is unstable and coarse
threshold-grid selection misses the best cutoff at high noise. Does increasing
the validation block to 256 seeds and selecting over all validation score
cutoffs fix the instability, beat fixed threshold 0.20 across the noise range,
and recover oracle performance at low noise?

## Pilot (disclosed)

Fresh test seeds 120150–120169; training seeds 31000–31039 (40 episodes);
validation pool 32000–32255 (256 seeds; nested sizes 16/64/256); noise bounds
0,1,2,5,7,10,12; fixed threshold 0.20. Baselines on the fresh test block:
oracle 8.4059 / success 1.00; always-state 7.4059 / 1.00; always-position
4.4017 / 0.50.

Team fixed-0.20 test nets by noise: 8.2059, 8.1059, 8.1059, 7.9059, 7.9059,
7.5054, 7.1048. Full-cutoff selection with N=16 gives nets 8.4059, 8.2059,
8.1059, 7.1048, 7.9059, 7.9059, 7.9059 (min 7.1048); N=64 gives 8.4059, 8.1059,
8.1059, 7.9059, 7.5054, 7.9059, 7.9059; **N=256 gives 8.4059, 8.1059, 8.1059,
7.9059, 7.9059, 7.9059, 7.9059** (average 8.0345 vs fixed 7.8342; never worse
than fixed). Coarse-grid N=256 gives 8.4059, 8.1059, 8.1059, 7.9059, 7.9059,
7.9059, 7.5054.

The pilot used cached per-seed outcomes: threshold choice combines each seed's
deterministic always-state and always-position episode outcomes because the
scout/target trajectory does not depend on the report precision choice.

## Method

- Task-layer contract is `world.drone.noisy-report-precision.v1` with the
  leak-free 3-feature observation from 0204: noisy target x/width, y/height,
  tick/max_steps (no scout state, no target velocity).
- Bouncing target speed 0.6, delay 30, 800 steps, `kp=1.0`, starts
  `{60, 96, 98, 99}` by `seed % 4`; position cost 1 vs state cost 3; one report
  at first visibility; oracle uses state iff true vx < 0.
- Noise bounds: `0.0, 1.0, 2.0, 5.0, 7.0, 10.0, 12.0`.
- Threshold grid: `0.05, 0.1, 0.2, 0.3, 0.5, 0.7`; fixed reference threshold
  0.20.
- For each noise, train one `StandardScaler` + `MLPClassifier(hidden=(64, 64),
  max_iter=300, random_state=0)` on 40 teacher episodes (seeds 31000–31039).
- Validation sizes: nested prefixes 16, 64, 256 of seeds 32000–32255.
- Selection modes:
  - `grid`: maximize validation mean net over the threshold grid;
  - `full_cutoff`: maximize validation mean net over midpoints between all
    unique validation model probabilities (with -1 and 1 sentinels), realizing
    every monotone cutoff on validation.
  - Ties break to the highest threshold (fewer state reports).
- Cached evaluation: for each validation/test seed, collect the leak-free
  feature at report time and cache deterministic episode outcomes under
  always-state and always-position; a selected threshold combines those cached
  outcomes by whether `p_post >= threshold`. Report-count/one-report checks
  still inspect both cached outcome rows.
- Baselines: oracle, always-state, always-position on test seeds.
- Replay: full-cutoff N=256 threshold at noise 12.0, seed 120150.

## Gates

| Gate | Threshold |
|---|---|
| H1 oracle success | ≥0.80 |
| H2 always-state success | ≥0.80 |
| H3 always-position fails | ≤0.60 |
| H4 large calibration no regression vs fixed-0.20 | N=256 full-cutoff net ≥ fixed net at every noise |
| H5 large calibration high-noise gain | at noise 10 and 12, N=256 full-cutoff ≥ fixed-0.20 +0.25 |
| H6 large calibration average gain | mean N=256 full-cutoff net ≥ mean fixed-0.20 +0.10 |
| H7 low-noise oracle | noise 0 N=256 full-cutoff net ≥ oracle −0.05 and success ≥0.90 |
| H8 large-validation stability | min-noise N=256 full-cutoff net ≥ min-noise N=16 full-cutoff +0.20 |
| H9 one report | exactly 1 per cached episode row |
| H10 hidden at reset | 100% of test episodes |
| H11 replay/hash | exact |
| H12 cost | rows/seconds/validation reported |

## Freeze rule

- All gates pass: larger validation + full-cutoff calibration fixes the 0205
  instability; no benchmark freeze.
- H1–H3 fail: task/baseline structure changed; stop.
- H4–H7 fail: larger validation/cutoff calibration does not improve; report
  negative or mixed honestly without tuning on test.
- H8 fail: validation-size stability claim not reproduced; report grid as
  observed.
- H9–H12 fail: reporting/determinism issue; fix before interpreting.
- Do not tune noise bounds, thresholds, validation seeds/sizes, tie-break,
  costs, starts, speed, delay, classifier size, teacher episodes, observation
  view, controller gains, test seeds, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim a general calibration law from one start set/grid.
- Change 0203–0205 recorded results.
- Mix drone and factory scores.
