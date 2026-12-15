# Experiment 0203 — Noisy partial-observation report precision

- **Status:** complete (positive noisy cost-aware reporter; all gates pass; no
  benchmark freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / noisy partial-observation report-precision task +
  learned cost-aware reporter
- **Task:** `world.drone.noisy-report-precision.v1`
- **Code:** `src/fabline/harness/drone_report_precision_noise.py`
- **CLI:** `python -m fabline drone-noisy-report-precision`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, RFC 0048, ADR 0079, ADR 0080, ADR 0081,
  experiments 0195–0202

## Result in one paragraph

**A learned cost-aware reporter still works with a noisy, position-only
decision view.** Across starts `{60, 96, 98, 99}` (50/50 pre/post-bounce;
targets hidden at reset 20/20), the reporter observes noisy target x/y (±1.0,
no velocity) and chooses `state` iff predicted post-bounce probability ≥ 0.20.
It reaches **1.00 success / 8.3126 net score / 2.10 cost / 0.55 state
reports**, versus oracle 1.00 / 8.4126 / 2.00 / 0.50, always-state 1.00 /
7.4126 / 3.00 / 1.00, and always-position 0.50 / 4.4080 / 1.00 / 0.00. All ten
gates pass; replay is exact. No benchmark freeze.

## Method

- Bouncing task: no obstacles, 800 steps, delay 30, `kp=1.0`, speed 0.6.
- Starts: target x in `{60, 96, 98, 99}` by `seed % 4`, y=50. Starts 60/96
  report pre-bounce; starts 98/99 report post-bounce and require velocity.
- Scout sends one report at first visibility; choice at send time:
  - `position`: `(x, y, send_tick)`, cost 1.0;
  - `state`: `(x, y, vx, vy, send_tick)`, cost 3.0.
- Selected payload is generated from canonical state at send time; noise
  affects the reporter's decision observation only.
- Blind receiver: lead for `state`, stale (initial velocity) for `position`.
- Net score = world score − report cost.
- Reporter observation: 25 features = scout own 6 (x, y, vx, vy, battery,
  alive; target-relative world features omitted) + 16 rays + noisy target
  x/y + tick/max_steps. Target velocity is not observed.
- Noise: per-episode deterministic uniform `[-1.0, 1.0]` on target x/y from
  `numpy.random.default_rng([seed, 9203])`.
- Learned reporter: `StandardScaler` + `MLPClassifier(hidden=(64, 64),
  max_iter=300, random_state=0)` fit on oracle post-bounce labels from 40
  teacher episodes (seeds 31000–31039; 20 state, 20 position). Action is
  `state` iff predicted post-bounce probability ≥ 0.20.
- Baselines: oracle, always-state, always-position, learned reporter.
- Replay: learned reporter episode, seed 110150.

## Formal results

| Policy | Net score | Success | Cost | State reports | Steps |
|---|---:|---:|---:|---:|---:|
| oracle | 8.4126 | 1.00 | 2.00 | 0.50 | 348.4 |
| always-state | 7.4126 | 1.00 | 3.00 | 1.00 | 348.4 |
| always-position | 4.4080 | 0.50 | 1.00 | 0.00 | 569.0 |
| **learned** | **8.3126** | **1.00** | **2.10** | **0.55** | **348.4** |

Rows: 40 teacher samples (20 state labels, 20 position labels); 5.3 s. Replay:
seed 110150, 348 actions, hash
`6fcd095422d0f1c477815942bb73087b932ca780d87bda40d48bc0f68267221f`.
Mean learned state probability: 0.514.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 oracle success | ≥0.80 | **pass**, 1.00 |
| H2 always-state success | ≥0.80 | **pass**, 1.00 |
| H3 always-position fails | ≤0.60 | **pass**, 0.50 |
| H4 learned success | ≥0.90 | **pass**, 1.00 |
| H5 learned beats always-state net | ≥ +0.50 | **pass**, +0.90 |
| H6 learned near oracle net | ≥ oracle −0.30 | **pass**, −0.10 |
| H7 one report | exactly 1 per episode | **pass** |
| H8 hidden at reset | 100% | **pass**, 20/20 |
| H9 replay/hash | exact | **pass** |
| H10 cost | rows/seconds/costs reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Partial noisy observation does not break the cost-aware decision.** The
  learned reporter still saves 0.90 net score over always-state and lands
  within 0.10 of oracle.
- **Thresholding matters more than argmax.** At p ≥ 0.40 the pilot missed a
  post-bounce episode (success 0.95); thresholds 0.20–0.30 all reach success
  1.00, and the payoff-derived 0.20 threshold is pre-registered.
- **The learned reporter spends 2.10 on average, not 2.00.** It sends one extra
  state report on a pre-bounce episode, a small cost-aware ambiguity penalty.
- **0204 audit caveat:** the 25-feature view includes scout own position, and
  reports fire at fixed range 30, so scout position + tick reconstructs target
  position. The flat noise sweep in 0204 exposed this; the leak-free 3-feature
  view loses to always-state at noise 10.0.
- **Noise only corrupts the decision stream.** The selected report payload uses
  canonical target state, isolating reporter decision quality from controller
  noise.
- **Medium-difficulty reporter.** The decision is separable from noisy position
  plus tick/start distribution, but is no longer a true velocity-sign lookup.
- **No benchmark freeze.** One start set, noise level, threshold, speed, delay,
  and cost pair.

## Next

1. Geometry-leak audit + leak-free noise sweep is 0204: full view leaks target
   position; leak-free net 8.1126 at noise ≤1.0, 7.1115 at 10.0 (below
   always-state).
2. A history-based reporter (frame stack / GRU) on the leak-free view or a
   report-cost-vs-precision sweep.
3. Phase-aware observation or turning-point sweep.
4. Do not tune noise bound, starts, threshold, costs, speed, delay, classifier
   size, teacher episodes, observation features, controller gains, seeds, or
   task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-noisy-report-precision.md`](../../tasks/drone-noisy-report-precision.md)
- Raw results: `results/drone-noisy-report-precision/` (ignored)
