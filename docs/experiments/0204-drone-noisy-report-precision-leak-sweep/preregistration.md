# Experiment 0204 — Geometry-leak audit and leak-free noisy report precision

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / reporter observation-leak audit + leak-free noise sweep
- **Task:** `world.drone.noisy-report-precision.v1` (diagnostic observation views)
- **Code:** `src/fabline/harness/drone_report_precision_leak_sweep.py`
- **CLI:** `python -m fabline drone-noisy-report-precision-sweep`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, RFC 0048, ADR 0079, ADR 0080, ADR 0081,
  experiments 0195–0203

## Question

The 0203 reporter observation includes the scout's own position while the report
fires at exactly the fixed 30-unit report range. That geometry can reconstruct
the target position and bypass the noisy target position channel. Does a
noise-bound sweep expose this leak? When the reporter sees only noisy target
x/y plus tick (no scout geometry), where does the learned reporter's cost
advantage over always-state disappear?

## Pilot (disclosed)

Evaluation seeds 110150–110169, training seeds 31000–31039, starts
`{60, 96, 98, 99}`, threshold 0.20. Baselines are independent of noise:
oracle net 8.4126 / success 1.00 / cost 2.00 / state reports 0.50;
always-state 7.4126 / 1.00 / 3.00 / 1.00; always-position 4.4080 / 0.50 /
1.00 / 0.00.

| View (features) | Noise | Net | Success | Cost | State reports |
|---|---:|---:|---:|---:|---:|
| full 0203 view (25) | 10.0 | 8.3126 | 1.00 | 2.10 | 0.55 |
| scout base + rays + tick, no target x/y (23) | 10.0 | 8.3126 | 1.00 | 2.10 | 0.55 |
| leak-free: noisy target x/y + tick (3) | 0.0–1.0 | 8.1126 | 1.00 | 2.30 | 0.65 |
| leak-free | 2.0 | 8.0126 | 1.00 | 2.40 | 0.70 |
| leak-free | 3.0–5.0 | 7.9126 | 1.00 | 2.50 | 0.75 |
| leak-free | 7.0–9.0 | 7.5126 | 0.95 | 2.40 | 0.70 |
| leak-free | 10.0 | 7.1115 | 0.90 | 2.30 | 0.65 |
| leak-free | 12.0 | 6.9115 | 0.85 | 2.00 | 0.50 |

Pilot full-view sweep was flat through 7.0 (net 8.3126 at every level), while
the leak-free view degrades and crosses below always-state at noise 10.0.

## Method

- Task-layer contract is 0203 (`world.drone.noisy-report-precision.v1`):
  bouncing target speed 0.6, delay 30, 800 steps, starts `{60, 96, 98, 99}` by
  `seed % 4`, position cost 1 vs state cost 3, one report at first visibility.
- Reporter views:
  - `full` (25 features): 0203 observation;
  - `scout_only` (23 features): full observation without noisy target x/y;
  - `leak_free` (3 features): noisy target x/width, y/height, tick/max_steps.
- Noise bounds: `0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 7.0, 8.0, 9.0, 10.0, 12.0`.
- Audit noise: 10.0; low-noise reference: 1.0.
- Each model is retrained per view/noise from 40 teacher episodes (seeds
  31000–31039; 20 state, 20 position) with `StandardScaler` +
  `MLPClassifier(64, 64, max_iter=300, random_state=0)`. Decision threshold is
  0.20 (same as 0203).
- Baselines: oracle, always-state, always-position.
- Replay: leak-free learned reporter at noise 10.0, seed 110150.

## Gates

| Gate | Threshold |
|---|---|
| H1 oracle success | ≥0.80 |
| H2 always-state success | ≥0.80 |
| H3 always-position fails | ≤0.60 |
| H4 full-view leak advantage at noise 10 | net ≥ always-state +0.50 and success ≥0.90 |
| H5 scout-only leak control at noise 10 | net ≥ always-state +0.50 and success ≥0.90 |
| H6 full minus leak-free gap at noise 10 | full net ≥ leak-free net +0.50 |
| H7 leak-free low-noise advantage at noise 1 | net ≥ always-state +0.50 and success ≥0.90 |
| H8 leak-free boundary loses at noise 10 | net < always-state and success <1.00 |
| H9 one report | exactly 1 per episode for every evaluated group |
| H10 hidden at reset | 100% of episodes |
| H11 replay/hash | exact |
| H12 cost | rows/seconds/views reported |

## Freeze rule

- All gates pass: geometry leak confirmed and leak-free boundary localized;
  no benchmark freeze.
- H1–H3 fail: task/baseline structure changed; stop.
- H4–H6 fail: geometry-leak hypothesis not confirmed; report the negative
  audit result and do not claim a leak.
- H7–H8 fail: leak-free boundary not where pilot indicated; report the grid
  honestly without tuning on test.
- H9–H12 fail: reporting/determinism issue; fix before interpreting.
- Do not tune noise bounds, audit noise, threshold, starts, costs, speed, delay,
  classifier size, teacher episodes, observation views, controller gains,
  seeds, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim a general sensing-noise law.
- Change 0203's recorded result; this is a diagnostic follow-up.
- Mix drone and factory scores.
