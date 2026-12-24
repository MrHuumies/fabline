# Experiment 0248 — Event-focused nonlinear drone control-dynamics prediction

- **Status:** preregistered
- **Date:** 2026-12-24
- **Type:** world #2 / event-focused nonlinear control-dynamics task audit
- **Task:** `world.drone.event-dynamics.v1` (task-layer prediction wrapper)
- **Code:** `src/fabline/harness/drone_event_dynamics.py`
- **CLI:** `python -m fabline drone-event-dynamics`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0126, experiment 0242

## Question

In 0242, regular 5-tick action-conditioned drone dynamics were
linear-saturated in-distribution; rare boundary/event windows dominated shift
squared error. Can an event-rich canonical regime expose a real nonlinear
event-prediction gap, and can a structured event-aware hybrid (smooth linear
base fit on non-event windows + gated random-forest residual correction on
pre-event features) capture target wall reflections, drone wall clamps, and
collision deaths better than copy, linear, and MLP baselines?

## Pilot (disclosed)

Pilot seeds: train `820150–820179`, test `820180–820194`, shift-wind
`820195–820209`, shift-speed `820210–820224`; formal seeds `830150–830224`
were not inspected before pre-registration. Contract: 4 drones, 12×12 plane,
dt 0.05, 300 ticks/episode, collision radius 1.0, base target velocities
`{(5,0), (-5,0), (0,5), (0,-5)}`, shift-speed target velocities
`{(4,0), (-4,0), (0,4), (0,-4)}`; train/test/shift-speed cycle base winds
`{(0,0), (±0.2,0), (0,±0.2)}`, shift-wind cycles unseen diagonals
`{(0.2,0.2), (-0.2,0.2), (0.2,-0.2), (-0.2,-0.2)}`; random uniform actions
seeded by `(seed, 0x51F7)`; 5-tick windows exclude terminal transitions.
State features 42 + 5-tick actions 40 = 82 base inputs; event features 130
(2 wind + 10 per drone + 4 per drone pair + 8 per target + 8 action-summary
per drone; all computed only from the current state and action window; the
pair closest-approach feature is a constant-velocity heuristic and the event
labels are derived from the canonical transition only for training/eval).
Pilot rows: train 8,501 (47.2% event windows), test 4,158 (46.7%), shift-wind
3,777 (55.8%), shift-speed 4,235 (41.5%). Test window event flags:
target_reflect 1,355, wall_clamp 828, death 48. Pilot 57.6 s.

| Split | Method | MSE | MAE | Cosine | Event MSE | Non-event MSE |
|---|---|---:|---:|---:|---:|---:|
| test | copy | 0.245620 | 0.067971 | 0.862951 | 0.524557 | 0.001645 |
| test | linear | 0.161319 | 0.103046 | 0.906129 | 0.245596 | 0.087605 |
| test | mlp | 0.357732 | 0.211680 | 0.811751 | 0.426534 | 0.297552 |
| test | event_hybrid | **0.003465** | **0.008815** | **0.998058** | **0.006792** | **0.000556** |
| shift-wind | copy | 0.249472 | — | — | 0.445859 | 0.001695 |
| shift-wind | linear | 0.156598 | — | — | 0.215556 | 0.082212 |
| shift-wind | event_hybrid | **0.004878** | — | — | **0.007943** | 0.001011 |
| shift-speed | copy | 0.129938 | — | — | 0.311505 | 0.001200 |
| shift-speed | linear | 0.098971 | — | — | 0.139223 | 0.070431 |
| shift-speed | event_hybrid | **0.077824** | — | — | **0.102180** | 0.060554 |

Pilot summary: hybrid test all MSE 0.003465 (ratios 0.014 vs copy, 0.021 vs
linear), event MSE 0.006792 (0.028× linear), non-event 0.000556 ≤ copy;
smooth non-event linear base MSE 0.000170 test / 0.000191 shift-wind /
0.000200 shift-speed. Gate classifier test accuracy 0.840 (recall 0.820,
314 false positives); shift-wind 0.812 (recall 0.810); shift-speed 0.765
(recall 0.857, 745 false positives). Hybrid test action sensitivity 0.008200
vs linear 0.014611 and copy 0.0. Shift-speed non-event degrades to 0.0606 vs
copy 0.0012 due gate false positives; overall shift-speed hybrid still beats
copy/linear (0.0778 vs 0.1299/0.0990) and this is reported honestly rather
than hidden. Pilot replay exact: first test seed 820180, 300 actions, hash
`19ef24223952061d60f43bf7cb133c53a68eb3fb7a5d4f357c10da333e1cdf21`.
All 11 pilot gates pass; formal design/gates unchanged and formal seeds
fresh.

## Method

- Task `world.drone.event-dynamics.v1`: task-layer dataset wrapper over
  existing canonical `DroneWorld`; no canonical state/physics/action/replay
  change.
- Event-rich small-arena regime: 12×12 plane, fast axis-moving targets that
  reflect at bounds, random thrust, opt-in collision radius 1.0. Events
  recorded per canonical step: target reflection (target velocity sign
  flips), wall clamp (surviving drone with prior nonzero velocity ends on a
  plane boundary), and death (alive flips false, typically collision).
- Splits: train 30 episodes (default 830150–830179), test 15 (830180–830194),
  shift-wind 15 (830195–830209), shift-speed 15 (830210–830224). Train/test
  share base winds and speed-5 target velocities; shift-wind uses unseen
  diagonal wind combinations; shift-speed uses unseen speed-4 target
  velocities with base winds.
- Baselines: copy; OLS linear on 82 state+action inputs; StandardScaler +
  64×64 MLPRegressor max_iter 300 random_state 0. Hybrid: linear base fit on
  non-event training windows (smooth transitions), random-forest residual on
  all training windows using the 130 pre-event features (50 trees,
  min_samples_leaf 2, random_state 0), hard-gated by a random-forest event
  classifier (same budget) with threshold 0.5.
- Metrics: all-window MSE/MAE/cosine with 200-sample bootstrap 95% CIs;
  event/non-event/event-type subset MSEs; exact replay on first test episode.

## Gates

| Gate | Threshold |
|---|---|
| H1 event-rich test | test event-window fraction ≥0.30 and all three event types present |
| H2 copy fails events | copy test event MSE ≥0.10 |
| H3 hybrid beats linear on events | hybrid test event MSE ≤0.25 × linear test event MSE |
| H4 hybrid beats copy/linear overall | hybrid test all MSE ≤0.25 × copy and ≤0.25 × linear test MSE |
| H5 hybrid smooth non-event | hybrid test non-event MSE ≤ copy test non-event MSE |
| H6 action conditioning | linear and hybrid test action sensitivity ≥1e-5 |
| H7 unseen-wind shift | hybrid shift-wind all MSE ≤0.25 × copy and ≤0.25 × linear shift-wind MSE, and hybrid shift-wind event MSE ≤0.25 × linear shift-wind event MSE |
| H8 unseen-speed shift overall | hybrid shift-speed all MSE ≤0.95 × copy and ≤0.95 × linear shift-speed MSE |
| H9 baselines finite | all test/shift-wind/shift-speed MSE/MAE/cosine finite |
| H10 replay/hash | exact (first test seed 830180) |
| H11 cost | rows/seeds/features/horizon/seconds reported |

## Freeze rule

- All gates pass: report event-focused nonlinear dynamics task positive and
  structured event hybrid useful; no benchmark freeze.
- Any gate fails: report mixed/negative honestly with exact failures; do not
  lower gates or retune horizon, arena, winds, target speeds, event features,
  forest budgets, thresholds, or seeds.
- H1/H2 fail: task/regime not event-rich/invalid; report.
- H3–H8 fail: report model-family failure with subset metrics.
- H9–H11 fail: determinism/reporting issue; fix before interpreting.
- Do not retune 0242 or earlier experiments.

## Do not

- Change canonical state/physics/collision/replay or frozen `drone-v0.1`.
- Add hidden state, future-event leaks, or new mechanics.
- Freeze a benchmark or mix drone/factory scores.
