# ADR 0126 — Add action-conditioned drone control-dynamics prediction task

- **Status:** accepted; **positive task audit** (0242; all 7 gates pass;
  linear beats copy on test MSE 0.000164 vs 0.000896 and cosine 0.999780 vs
  0.998745, action sensitivity 0.009892; linear-saturated in-distribution,
  MLP weaker; shift linear MAE/cosine better than copy but MSE tied/slightly
  worse; no retuning; frozen `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-23
- **Related:** RFC 0046, RFC 0048, RFC 0050, ADR 0067, ADR 0108, ADR 0115,
  ADR 0118, ADR 0124, ADR 0125, [world card](../worlds/drone.md),
  [task card](../tasks/drone-control-dynamics.md), experiments 0231–0242

## Context

World #2 had control, sensing, communication, collision, formation, noise,
delay, wind, and velocity-coverage tasks, but no action-conditioned dynamics /
world-model prediction task. Item 57 in the drone world roadmap listed
"next-state/world model" as an open axis. The 2D drone dynamics are
deterministic, fixed-step, and canonical-state based, so a task-layer prediction
wrapper can test whether models learn action consequences over a short horizon
without changing canonical physics or replay.

A pilot on validation splits (train 700150–700179, test 700180–700191, shift
700192–700203) with 80 ticks was linear-exact (test MSE 3.5e-12, no boundary
or event effects). We extended episode ticks to 300 on validation seeds only
before pre-registration to include boundary/event dynamics. Final pilot linear
test MSE 0.000582 vs copy 0.000902 and cosine 0.999281 vs 0.998721; all 7
pilot gates passed. Formal design/gates were fixed before formal seeds
710150–710203.

## Decision

Add experiment/code 0242 with:

- New task contract `world.drone.control-dynamics.v1` (task-layer dataset
  wrapper over existing `DroneWorld`; no canonical state/physics change).
- 4 drones, 100×100 plane, dt 0.05, 300 ticks/episode, collision radius 1.0,
  no obstacles; random uniform actions seeded by `(seed, 0x51F7)`.
- State features 42 (per-drone x/y/vx/vy/battery/alive; target x/y; target
  velocity vx/vy; wind x/y), plus 5-tick action sequence (40) = 82 input;
  target is 42-state features 5 ticks ahead.
- Splits: 30 train / 12 test / 12 shift episodes; train/test cycle winds
  `{(0,0), (±0.2,0), (0,±0.2)}` and target velocities `{(0,0), (0.6,0),
  (0.3,0.3)}`; shift uses unseen winds `{(0.4,0.4), (-0.4,0.4)}` and target
  velocities `{(1.2,0), (-0.6,0.3)}`.
- Baselines: copy, OLS linear, StandardScaler + 64×64 MLP max_iter 300;
  metrics MSE/MAE/cosine with 200-sample bootstrap CIs; action sensitivity;
  exact replay check.
- Pre-registered H1–H7; no task/world core changes, frozen `drone-v0.1`
  untouched, no benchmark freeze.

## Consequences

- Formal 0242: test linear MSE 0.000164 vs copy 0.000896 (ratio 0.183), MAE
  0.002606 vs 0.010464, cosine 0.999780 vs 0.998745; action sensitivity
  0.009892 for linear (copy 0.0, MLP 0.016530). MLP test MSE 0.032664, cosine
  0.957188.
- Shift: linear MAE 0.008016 vs copy 0.013040 and cosine 0.997732 vs 0.997567,
  but MSE 0.002871 vs 0.002848 (rare boundary/event errors); MLP shift MSE
  0.190085.
- All 7 gates pass; `positive = true`. Replay exact: first test seed 710180,
  300 actions, hash
  `cb3aacf059d5f65f571ef2507dca9a49c60b18410eaf16fd84a5efb5433e0c68`.
- Rows 8,850 train / 3,540 test / 3,540 shift; 7.6 s.
- The task is valid and action-sensitive but **linear-saturated
  in-distribution**; MLP does not beat linear. Report this honestly as a
  negative neural-world-model result, not a benchmark freeze. Do not retune
  0242. Frozen `drone-v0.1` unchanged; no benchmark freeze.

## Alternatives

- **Use the 80-tick horizon.** Rejected after pilot: linear was exact
  (MSE 3.5e-12) and the task had no boundary/event content.
- **Add obstacles or nonlinear event curricula.** Deferred to a new
  pre-registration; current contract keeps canonical state fully observed.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
