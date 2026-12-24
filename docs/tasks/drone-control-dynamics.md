# Task card — drone action-conditioned control dynamics

- **Task ID:** `world.drone.control-dynamics.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0242; 7/7 gates); linear-saturated
  in-distribution; MLP weaker; no frozen benchmark
- **World:** `drone` world #2 (2D point-mass, 4 drones)
- **Owner:** FABLINE
- **Date:** 2026-12-23
- **RFC:** [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md),
  [`0126-drone-control-dynamics.md`](../decisions/0126-drone-control-dynamics.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

Predict the canonical multi-drone state 5 ticks ahead from the current
canonical state features plus the 5-tick action sequence. Unlike passive
next-state prediction, the input includes actions, so the model must learn
action consequences under thrust, drag, wind, moving targets, walls, battery,
and opt-in collision.

## Contract

- 4 drones; 100×100 plane; dt 0.05; 300 ticks/episode; collision radius 1.0;
  no obstacles; target radius 1.0.
- **State features (42):** per drone `(x/width, y/height, vx/thrust_max,
  vy/thrust_max, battery/battery_capacity, alive)`; per target `(x/width,
  y/height)`; per target velocity `(vx/thrust_max, vy/thrust_max)`;
  `(wind_x/thrust_max, wind_y/thrust_max)`.
- **Action features:** flattened 5-tick sequence of continuous per-drone
  thrust in `[-1,1]` = 5 × 4 × 2 = 40; input = 82.
- **Target:** 42-state features 5 ticks ahead.
- **Data generation:** seeded uniform random actions per drone/tick from
  `(seed, 0x51F7)`; windows exclude transitions with terminal success.
- **Splits:** 30 train episodes (seeds 710150–710179), 12 test (710180–710191),
  12 shift (710192–710203); train/test cycle winds `{(0,0), (±0.2,0),
  (0,±0.2)}` and target velocities `{(0,0), (0.6,0), (0.3,0.3)}`; shift uses
  unseen winds `{(0.4,0.4), (-0.4,0.4)}` and target velocities `{(1.2,0),
  (-0.6,0.3)}`.
- **Metrics:** MSE, MAE, mean cosine with 200-sample bootstrap 95% CIs; action
  sensitivity via zeroing the action block.
- **Baselines:** copy (current state), linear (OLS on intercept + input),
  MLP (StandardScaler + 64×64 MLPRegressor max_iter 300, random_state 0).

## Results — 0242

Pilot validation splits 700150–700203; formal seeds 710150–710203. Formal
rows: 8,850 train / 3,540 test / 3,540 shift; 7.6 s.

| Split | Method | MSE | MAE | Cosine | MSE 95% CI |
|---|---|---:|---:|---:|---|
| test | copy | 0.00089588 | 0.01046422 | 0.99874482 | [0.00086036, 0.00093384] |
| test | linear | **0.00016418** | **0.00260607** | **0.99977993** | [0.00013377, 0.00019780] |
| test | mlp | 0.03266415 | 0.13505799 | 0.95718805 | [0.03229221, 0.03303685] |
| shift | copy | 0.00284767 | 0.01303964 | 0.99756742 | [0.00254186, 0.00315967] |
| shift | linear | 0.00287097 | **0.00801572** | **0.99773166** | [0.00244740, 0.00325988] |
| shift | mlp | 0.19008461 | 0.34900287 | 0.91903711 | [0.18777692, 0.19221839] |

Action sensitivity: copy 0.0, linear 0.009892, MLP 0.016530. Replay exact:
first test episode seed 710180, 300 actions, hash
`cb3aacf059d5f65f571ef2507dca9a49c60b18410eaf16fd84a5efb5433e0c68`.

## Gates

| Gate | Threshold | 0242 |
|---|---|---|
| H1 linear beats copy MSE | linear test MSE ≤0.80 × copy test MSE | pass, 0.000164 vs 0.000896 (ratio 0.183) |
| H2 linear beats copy cosine | linear test cosine ≥ copy +1e-4 | pass, 0.999780 vs 0.998745 |
| H3 action conditioning | linear action sensitivity ≥1e-5 | pass, 0.009892 |
| H4 baselines finite | all test/shift MSE/MAE/cosine finite | pass |
| H5 shift linear beats copy MAE | linear shift MAE ≤ copy shift MAE | pass, 0.008016 vs 0.013040 |
| H6 replay/hash | exact (first test seed 710180) | pass |
| H7 cost | rows/seeds/features/horizon/seconds reported | pass |

## Known pitfalls

- **In-distribution dynamics are linear-saturated.** The regular physics is
  piecewise linear, so OLS fits test nearly exactly under this contract; this
  is not a neural world-model advantage. The initial 80-tick pilot was
  linear-exact (MSE 3.5e-12); 300 ticks adds rare boundary/event effects.
- **MLP is weaker than copy** under the shared 64×64 max_iter 300 budget
  (test MSE 0.0327); do not treat MLP failure as lack of action signal; linear
  action sensitivity is 0.0099.
- **Shift MSE is not improved.** Unseen wind/target-velocity combinations let
  linear beat copy on MAE/cosine but rare boundary/event errors make shift MSE
  slightly worse (0.002871 vs 0.002848). Report both honestly.
- **A good next-state model is not a planner.** This is a prediction task, not
  control or planning; no benchmark freeze.
- **No obstacles in this contract.** Obstacles/collisions are rare;
  event-heavy dynamics was added separately as
  `world.drone.event-dynamics.v1` (experiment 0248, mixed; see
  [`drone-event-dynamics.md`](drone-event-dynamics.md)).
- **Outside frozen `drone-v0.1`.** Do not mix drone and factory scores.

## Next

1. Report positive action-conditioned dynamics task audit and linear
   saturation; do not tune 0242.
2. Offline recovery-flight-log control/coverage (0243–0246) and event-focused
   nonlinear dynamics (0248, mixed) are separate experiments; model-based
   control remains open and requires a fresh pre-registration.
3. Future benchmark version (`drone-v0.2`) only if promoted; do not modify
   frozen `drone-v0.1`.

## Changelog

- 2026-12-23 — card created; 0242 task audit and baselines added.
