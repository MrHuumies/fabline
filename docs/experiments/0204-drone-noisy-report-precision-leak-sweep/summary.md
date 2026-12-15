# Experiment 0204 — Geometry-leak audit and leak-free noisy report precision

- **Status:** complete (positive diagnostic audit + leak-free boundary sweep;
  all gates pass; no benchmark freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / reporter observation-leak audit + leak-free noise sweep
- **Task:** `world.drone.noisy-report-precision.v1` (diagnostic observation
  views)
- **Code:** `src/fabline/harness/drone_report_precision_leak_sweep.py`
- **CLI:** `python -m fabline drone-noisy-report-precision-sweep`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, RFC 0048, ADR 0079, ADR 0080, ADR 0081, ADR 0082,
  experiments 0195–0203

## Result in one paragraph

**The 0203 observation leaks target position through scout geometry; removing
scout state reveals noise degradation and a boundary.** At noise 10.0, the full
25-feature view scores **8.3126 net / 1.00 success / 2.10 cost / 0.55 state
reports**. Removing the noisy target x/y channels entirely (23-feature
`scout_only` control) gives the **identical** 8.3126 / 1.00 / 2.10 / 0.55,
proving the scout's own state + tick reconstructs target position because
reports fire at exactly range 30. The leak-free 3-feature view (noisy target
x/y + tick) scores **7.1115 / 0.90 / 2.30 / 0.65**, below always-state 7.4126.
Across the leak-free sweep, net falls from 8.1126 at noise ≤1.0 to 6.9112 at
noise 12.0; success falls 1.00 → 0.85. All twelve gates pass; replay is exact.
No benchmark freeze.

## Method

- Task-layer contract is 0203 (`world.drone.noisy-report-precision.v1`):
  bouncing target speed 0.6, delay 30, 800 steps, starts `{60, 96, 98, 99}` by
  `seed % 4`, position cost 1 vs state cost 3, one report at first visibility.
- Reporter views:
  - `full` (25 features): 0203 observation (scout own 6 + 16 rays + noisy
    target x/y + tick);
  - `scout_only` (23 features): full observation without noisy target x/y;
  - `leak_free` (3 features): noisy target x/width, y/height, tick/max_steps.
- Noise bounds: `0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 7.0, 8.0, 9.0, 10.0, 12.0`.
- Audit noise: 10.0; low-noise reference: 1.0.
- Each model is retrained per view/noise from 40 teacher episodes (seeds
  31000–31039; 20 state, 20 position) with `StandardScaler` +
  `MLPClassifier(hidden=(64, 64), max_iter=300, random_state=0)`. Decision
  threshold is 0.20 (same as 0203).
- Baselines: oracle, always-state, always-position.
- Replay: leak-free learned reporter at noise 10.0, seed 110150.

## Formal results

### Baselines (independent of noise)

| Policy | Net score | Success | Cost | State reports |
|---|---:|---:|---:|---:|
| oracle | 8.4126 | 1.00 | 2.00 | 0.50 |
| always-state | 7.4126 | 1.00 | 3.00 | 1.00 |
| always-position | 4.4080 | 0.50 | 1.00 | 0.00 |

### Leak-free sweep (3 features: noisy target x/y, tick)

| Noise | Net score | Success | Cost | State reports |
|---:|---:|---:|---:|---:|
| 0.0 | 8.1126 | 1.00 | 2.30 | 0.65 |
| 0.5 | 8.1126 | 1.00 | 2.30 | 0.65 |
| 1.0 | 8.1126 | 1.00 | 2.30 | 0.65 |
| 2.0 | 8.0126 | 1.00 | 2.40 | 0.70 |
| 3.0 | 7.9126 | 1.00 | 2.50 | 0.75 |
| 5.0 | 7.9126 | 1.00 | 2.50 | 0.75 |
| 7.0 | 7.5121 | 0.95 | 2.40 | 0.70 |
| 8.0 | 7.5121 | 0.95 | 2.40 | 0.70 |
| 9.0 | 7.5121 | 0.95 | 2.40 | 0.70 |
| 10.0 | 7.1115 | 0.90 | 2.30 | 0.65 |
| 12.0 | 6.9112 | 0.85 | 2.00 | 0.50 |

### Geometry-leak audit at noise 10.0

| View | Features | Net score | Success | Cost | State reports |
|---|---:|---:|---:|---:|---:|
| full | 25 | 8.3126 | 1.00 | 2.10 | 0.55 |
| scout_only | 23 | 8.3126 | 1.00 | 2.10 | 0.55 |
| leak_free | 3 | 7.1115 | 0.90 | 2.30 | 0.65 |

Rows: 40 teacher samples (20 state labels, 20 position labels); 25.8 s;
hidden at reset 20/20. Replay: seed 110150, leak-free, noise 10.0, 348 actions,
hash `6fcd095422d0f1c477815942bb73087b932ca780d87bda40d48bc0f68267221f`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 oracle success | ≥0.80 | **pass**, 1.00 |
| H2 always-state success | ≥0.80 | **pass**, 1.00 |
| H3 always-position fails | ≤0.60 | **pass**, 0.50 |
| H4 full-view leak advantage at noise 10 | net ≥ state +0.50, success ≥0.90 | **pass**, +0.90 / 1.00 |
| H5 scout-only leak control at noise 10 | net ≥ state +0.50, success ≥0.90 | **pass**, +0.90 / 1.00 |
| H6 full minus leak-free gap at noise 10 | full ≥ leak-free +0.50 | **pass**, +1.20 |
| H7 leak-free low-noise advantage at noise 1 | net ≥ state +0.50, success ≥0.90 | **pass**, +0.70 / 1.00 |
| H8 leak-free boundary loses at noise 10 | net < state, success <1.00 | **pass**, 7.11 < 7.41, 0.90 |
| H9 one report | exactly 1 per episode for every group | **pass** |
| H10 hidden at reset | 100% | **pass**, 20/20 |
| H11 replay/hash | exact | **pass** |
| H12 cost | rows/seconds/views reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **The 0203 full view is geometry-leaky.** Reports trigger exactly at report
  range 30; scout own position + tick can reconstruct target position, so
  removing noisy target x/y (`scout_only`) leaves performance identical at
  noise 10.0.
- **The leak-free view is noise-sensitive.** Net drops from 8.1126 to 7.1115
  and success from 1.00 to 0.90 at noise 10.0; the cost advantage over
  always-state disappears between noise 9.0 and 10.0 in this grid.
- **The reporter is over-cautious even at zero noise.** Leak-free state reports
  start at 0.65 (vs oracle 0.50) because the threshold is 0.20 and the 3-feature
  model cannot sharply resolve every pre-bounce start; cost is 2.30 vs 2.00.
- **Plateaus reflect finite seeds and thresholded MLP decisions.** The sweep is
  a boundary map for this task, not a smooth noise law.
- **0203's numeric result stands, but its interpretation needs the 0204
  caveat.** The 25-feature observation did not isolate the noisy position
  channel.
- **No benchmark freeze.** One start set, noise grid, threshold, speed, delay,
  and cost pair.

## Next

1. Threshold sweep + validation-calibration audit is 0205: no single threshold
   spans noise; 16-seed calibration is mixed.
2. A history-based reporter (frame stack or GRU) or cost-ratio sweep on the
   leak-free view.
3. A phase-aware observation or turning-point sweep.
4. Do not tune noise bounds, audit noise, threshold, starts, costs, speed,
   delay, classifier size, teacher episodes, observation views, controller
   gains, seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-noisy-report-precision.md`](../../tasks/drone-noisy-report-precision.md)
- Raw results: `results/drone-noisy-report-precision-sweep/` (ignored)
