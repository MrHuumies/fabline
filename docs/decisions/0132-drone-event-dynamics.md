# ADR 0132 — Add event-focused nonlinear drone dynamics prediction task

- **Status:** accepted; **mixed** (0248; 9/11 gates pass; H7/H8 fail.
  In-distribution event-rich hybrid positive: test MSE 0.00977 vs linear
  0.15179 / copy 0.24627, event MSE 0.02034 vs 0.24184, non-event 0.000237
  vs copy 0.001569. Unseen-wind shift all 0.03818 beats copy 0.24808 and
  linear 0.15547, but event MSE 0.07620 misses ≤0.25× linear event (0.314×).
  Unseen-speed shift all 0.10796 beats copy 0.12935 but loses to linear
  0.09166, with non-event 0.08703 vs copy 0.00124. No retuning; frozen
  `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-24
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0126, ADR 0131,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-event-dynamics.md), experiments 0242, 0248

## Context

Experiment 0242 added action-conditioned 5-tick drone control-dynamics
prediction and was a positive task audit but linear-saturated in-distribution;
rare boundary/target-bounce event windows dominated shift MSE. World #2 item
57 listed event-focused/nonlinear dynamics and model-based control as open.
We asked whether an event-rich canonical regime could expose a real nonlinear
event-prediction gap and whether a structured event-aware hybrid could
capture target wall reflections, drone wall clamps, and collision deaths.

A pilot on validation seeds 820150–820224 passed all 11 gates: event-aware
hybrid test MSE 0.003465 (0.014× copy, 0.021× linear), event MSE 0.006792
(0.028× linear), non-event 0.000556 ≤ copy; shift-wind hybrid all 0.004878
and shift-speed all 0.077824 (beating copy 0.129938 / linear 0.098971).
Formal seeds 830150–830224 were held out and design/gates fixed before formal
inspection.

## Decision

Add experiment/code 0248 with:

- New task contract `world.drone.event-dynamics.v1` (task-layer dataset
  wrapper over existing canonical `DroneWorld`; no canonical state/physics
  change).
- Event-rich 12×12 plane, 4 drones, dt 0.05, 300 ticks/episode, collision
  radius 1.0; base target velocities `{(5,0), (-5,0), (0,5), (0,-5)}`;
  shift-speed velocities `{(4,0), (-4,0), (0,4), (0,-4)}`; base winds
  `{(0,0), (±0.2,0), (0,±0.2)}`; shift-wind `{(0.2,0.2), (-0.2,0.2),
  (0.2,-0.2), (-0.2,-0.2)}`; random uniform actions seeded by
  `(seed, 0x51F7)`; 5-tick windows exclude terminal transitions.
- Splits: 30 train / 15 test / 15 shift-wind / 15 shift-speed episodes
  (default formal seeds 830150–830224); 42 state + 40 action = 82 base
  inputs; 130 pre-event features (wind, per-drone wall/velocity/outward
  proxies, per-pair closest-approach features, per-target wall/velocity
  proxies, per-drone action summaries).
- Events recorded per canonical step: target velocity sign flip
  (`target_reflect`), surviving drone with prior nonzero velocity ending on a
  boundary (`wall_clamp`), and alive→dead flip (`death`).
- Baselines: copy, OLS linear, StandardScaler + 64×64 MLPRegressor max_iter
  300 random_state 0. Event hybrid: OLS linear base fit on non-event training
  windows + random-forest residual (50 trees, min_samples_leaf 2,
  random_state 0) on all training windows using 130 event features,
  hard-gated by random-forest event classifier (same budget, threshold 0.5).
- Pre-registered H1–H11 (event-rich test, copy fails events, hybrid beats
  linear events, hybrid test overall, smooth non-event, action conditioning,
  unseen-wind shift, unseen-speed shift overall, finite baselines, replay
  hash, cost); no task/world core changes, frozen `drone-v0.1` untouched, no
  benchmark freeze.

## Consequences

- Formal 0248 rows: 8,225 train / 4,189 test / 3,431 shift-wind / 4,124
  shift-speed; 44.1 s; test event fraction 0.4743 (windows containing
  target_reflect 1,381 / wall_clamp 867 / death 54).
- Test: copy MSE 0.246273, linear 0.151789, MLP 0.317373, hybrid 0.009772
  (0.040× copy, 0.064× linear); event subset copy 0.517456, linear 0.241844,
  hybrid 0.020339; non-event copy 0.001569, linear 0.070527, hybrid 0.000237;
  smooth base non-event 0.000205. Action sensitivity linear 0.013708, hybrid
  0.007674, copy 0.0.
- Shift-wind: copy 0.248080, linear 0.155465, MLP 0.363646, hybrid 0.038182;
  event subset copy 0.496614, linear 0.242987, hybrid 0.076199; non-event
  hybrid 0.000495 vs copy 0.001710.
- Shift-speed: copy 0.129347, linear 0.091665, MLP 0.318603, hybrid 0.107962;
  event subset copy 0.283455, linear 0.128963, hybrid 0.133145; non-event
  hybrid 0.087028 vs copy 0.001243; smooth base non-event 0.000196.
- Gate diagnostics (threshold 0.5): test acc 0.868 / recall 0.881 / 317 FP;
  shift-wind 0.838 / 0.891 / 368 FP; shift-speed 0.788 / 0.843 / 579 FP.
- Gate outcomes: H1–H6 and H9–H11 pass; **H7 fails** because shift-wind hybrid
  event MSE 0.076199 > 0.25 × linear event 0.060747 (0.314×), despite overall
  passing both all-MSE thresholds; **H8 fails** because shift-speed hybrid
  0.107962 > 0.95 × linear 0.091665 (1.178×), despite beating copy.
  `positive = false` (9/11 gates). Mixed result reported honestly; no gates
  lowered, no retuning.
- Replay exact: first test seed 830180, 300 actions, hash
  `d567dce8f533910c0f45d116f0343a69da76b1bb5322aa24d6130e86d844a45d`.
- Event-rich canonical dynamics is a real nonlinear discriminator
  in-distribution, but this event-feature tree/forest hybrid does not clear
  both OOD shift gates. Unseen speed regimes are a boundary; future work would
  need a new pre-registration. Frozen `drone-v0.1` unchanged; no benchmark
  freeze.

## Alternatives

- **Add obstacles or a new bounce mechanic.** Rejected: canonical target
  reflection, wall clamp, and collision death already provide event-rich
  behavior without changing physics.
- **Lower H7/H8 or retune forest budgets/thresholds on formal seeds.**
  Rejected: gates and seeds were pre-registered; report mixed honestly.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
