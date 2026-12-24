# Task card — drone event-focused nonlinear control dynamics

- **Task ID:** `world.drone.event-dynamics.v1`
- **Version:** 0.1.0
- **Status:** task audit **mixed** (0248; 9/11 gates pass; H7/H8 fail):
  in-distribution event-rich prediction strongly positive (event hybrid test
  MSE 0.00977 vs linear 0.15179 / copy 0.24627), shift-wind overall beats
  copy/linear but misses strict event threshold, shift-speed loses to linear
  and degrades non-event; no frozen benchmark
- **World:** `drone` world #2 (2D point-mass, 4 drones)
- **Owner:** FABLINE
- **Date:** 2026-12-24
- **RFC:** [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md),
  [`0126-drone-control-dynamics.md`](../decisions/0126-drone-control-dynamics.md),
  [`0132-drone-event-dynamics.md`](../decisions/0132-drone-event-dynamics.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

Predict the canonical multi-drone state 5 ticks ahead in an event-rich
canonical regime: a small 12×12 bounded plane with fast axis-moving targets
that reflect at bounds, random continuous thrust, wall clamps, opt-in
collision radius 1.0, and occasional collision deaths. Unlike the
linear-saturated regular 0242 regime, nearly half of test windows contain a
discrete event; the task tests whether models represent those event
discontinuities and whether event-aware structure generalizes to unseen wind
and target-speed combinations.

## Contract

- 4 drones; 12×12 plane; dt 0.05; 300 ticks/episode; collision radius 1.0;
  no obstacles; target radius 1.0.
- **Base features (82):** 42 state features per 0242 (`x/width, y/height,
  vx/thrust_max, vy/thrust_max, battery/battery_capacity, alive` per drone;
  target x/y; target velocity vx/vy; wind x/y) + flattened 5-tick action
  sequence (5 × 4 × 2 = 40). Target: 42-state features 5 ticks ahead.
- **Event features (130):** 2 wind + 10 per drone (normalized wall distances,
  min-wall fraction, velocity components, absolute speeds, outward-wall
  speed) + 4 per drone pair (distance, closing speed, constant-velocity
  closest approach over horizon, close flag) + 8 per target (position/wall
  distances/velocity components/outward-wall proxy) + 8 action-summary values
  per drone (mean/min/max/last per axis). Computed only from current state and
  action window.
- **Events per canonical step:** `target_reflect` (target velocity sign
  flips), `wall_clamp` (surviving drone with prior nonzero velocity ends on a
  plane boundary), `death` (alive flips false, typically collision).
- **Data generation:** seeded uniform random actions per drone/tick from
  `(seed, 0x51F7)`; 5-tick windows exclude terminal transitions.
- **Splits (formal):** 30 train episodes (830150–830179), 15 test
  (830180–830194), 15 shift-wind (830195–830209), 15 shift-speed
  (830210–830224). Base target velocities `{(5,0), (-5,0), (0,5), (0,-5)}`;
  shift-speed `{(4,0), (-4,0), (0,4), (0,-4)}`; base winds `{(0,0), (±0.2,0),
  (0,±0.2)}`; shift-wind `{(0.2,0.2), (-0.2,0.2), (0.2,-0.2),
  (-0.2,-0.2)}`.
- **Baselines:** copy; OLS linear on 82 base inputs; StandardScaler + 64×64
  MLPRegressor max_iter 300 random_state 0. Event hybrid: OLS linear base fit
  on non-event training windows + random-forest residual (50 trees,
  min_samples_leaf 2, random_state 0, all training windows, 130 event
  features) hard-gated by a random-forest event classifier (same budget,
  threshold 0.5).
- **Metrics:** MSE/MAE/cosine with 200-sample bootstrap 95% CIs; all/event/
  non-event/target_reflect/wall_clamp/death subset MSE; action sensitivity
  via zeroing action features; replay exact on first test episode.

## Results — 0248

Pilot seeds 820150–820224; formal seeds 830150–830224. Formal rows: 8,225
train / 4,189 test / 3,431 shift-wind / 4,124 shift-speed; 44.1 s. Test event
window fraction 0.4743; windows containing target_reflect 1,381, wall_clamp
867, death 54. Replay exact: first test seed 830180, 300 actions, hash
`d567dce8f533910c0f45d116f0343a69da76b1bb5322aa24d6130e86d844a45d`.

| Split | Method | MSE | MAE | Cosine |
|---|---|---:|---:|---:|
| test | copy | 0.246273 | 0.067141 | 0.861070 |
| test | linear | 0.151789 | 0.098672 | 0.910477 |
| test | mlp | 0.317373 | 0.217574 | 0.821570 |
| test | event_hybrid | **0.009772** | **0.010212** | **0.994282** |
| shift-wind | copy | 0.248080 | 0.069713 | 0.862673 |
| shift-wind | linear | 0.155465 | 0.099759 | 0.908821 |
| shift-wind | mlp | 0.363646 | 0.228099 | 0.808090 |
| shift-wind | event_hybrid | **0.038182** | **0.016371** | **0.985094** |
| shift-speed | copy | 0.129347 | 0.048734 | 0.903021 |
| shift-speed | linear | **0.091665** | 0.081785 | **0.931564** |
| shift-speed | mlp | 0.318603 | 0.212450 | 0.805064 |
| shift-speed | event_hybrid | 0.107962 | **0.037450** | 0.927749 |

Event-subset MSE (test): copy all 0.246273 / event 0.517456 / non-event
0.001569; linear 0.151789 / 0.241844 / 0.070527; hybrid 0.009772 / 0.020339 /
0.000237. Shift-wind event MSE copy 0.496614 / linear 0.242987 / hybrid
0.076199; non-event copy 0.001710 / linear 0.068706 / hybrid 0.000495.
Shift-speed event MSE copy 0.283455 / linear 0.128963 / hybrid 0.133145;
non-event copy 0.001243 / linear 0.060661 / hybrid 0.087028. Smooth linear
base non-event MSE 0.000205 test / 0.000194 shift-wind / 0.000196 shift-speed.
Action sensitivity: copy 0.0, linear 0.013708, MLP 0.060899, hybrid 0.007674.
Gate diagnostics (threshold 0.5): test accuracy 0.868 / recall 0.881 / 317 FP;
shift-wind 0.838 / 0.891 / 368 FP; shift-speed 0.788 / 0.843 / 579 FP.

## Gates

| Gate | Threshold | 0248 |
|---|---|---|
| H1 event-rich test | event fraction ≥0.30 and all three event types | pass, 0.4743; all present |
| H2 copy fails events | copy test event MSE ≥0.10 | pass, 0.517456 |
| H3 hybrid beats linear on events | hybrid test event ≤0.25 × linear event | pass, 0.020339 vs 0.241844 (0.084×) |
| H4 hybrid beats copy/linear overall | hybrid test all ≤0.25 × copy and ≤0.25 × linear | pass, 0.009772 vs 0.246273 (0.040×) / 0.151789 (0.064×) |
| H5 hybrid smooth non-event | hybrid test non-event ≤ copy non-event | pass, 0.000237 vs 0.001569 |
| H6 action conditioning | linear and hybrid sensitivity ≥1e-5 | pass, 0.013708 / 0.007674 |
| H7 unseen-wind shift | hybrid shift-wind all ≤0.25 × copy/linear and event ≤0.25 × linear event | **fail**: all 0.038182 passes, but event 0.076199 >0.060747 (0.314×) |
| H8 unseen-speed shift overall | hybrid shift-speed all ≤0.95 × copy and ≤0.95 × linear | **fail**: 0.107962 ≤0.95×copy, but >0.95×linear 0.087082 (1.178×) |
| H9 baselines finite | all split MSE/MAE/cosine finite | pass |
| H10 replay/hash | exact (first test seed 830180) | pass |
| H11 cost | rows/seeds/features/horizon/seconds reported | pass |

## Known pitfalls

- **In-distribution event hybrid is positive, OOD is mixed.** Do not headline
  only the test win: shift-wind event error misses the pre-registered ratio
  and shift-speed loses to linear.
- **Event gate false positives hurt smooth transitions.** On shift-speed the
  classifier has 579 false positives and applies residual corrections to
  non-event windows (hybrid non-event 0.087 vs copy 0.0012; smooth base alone
  0.00020). The forest residual extrapolates poorly to unseen target speed.
- **Driver/tree models are not smooth extrapolators.** Linear beats hybrid on
  shift-speed overall; event features are normalized but forest splits seen
  at speed 5 do not interpolate to speed 4 robustly.
- **MLP is weak under the shared budget** (test MSE 0.317) as in 0242; do not
  read it as a lack of action signal (linear sensitivity 0.0137).
- **Task is prediction only.** No controller/planner claim; model-based
  control remains open.
- **Outside frozen `drone-v0.1`.** No benchmark freeze; do not retune 0248.

## Next

1. Report mixed 0248 honestly; do not lower H7/H8 or retune forest
   budgets/features/thresholds/seeds.
2. Future event-dynamics work (speed-aware curriculum, other model families)
   or model-based control requires fresh pre-registrations.
3. Future benchmark version (`drone-v0.2`) only if promoted; do not modify
   frozen `drone-v0.1`.

## Changelog

- 2026-12-24 — card created; 0248 mixed task audit and event hybrid added.
