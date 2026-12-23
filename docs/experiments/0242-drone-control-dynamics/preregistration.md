# Experiment 0242 — Action-conditioned drone control-dynamics prediction

- **Status:** preregistered
- **Date:** 2026-12-23
- **Type:** world #2 / action-conditioned control-dynamics prediction task audit
- **Task:** `world.drone.control-dynamics.v1`
- **Code:** `src/fabline/harness/drone_control_dynamics.py`
- **CLI:** `python -m fabline drone-control-dynamics`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0048, RFC 0050, ADR 0067, ADR 0108, ADR 0115,
  ADR 0118, ADR 0124, ADR 0125, experiments 0231–0241

## Question

Can the 2D drone world support an action-conditioned control-dynamics
prediction task: given canonical multi-drone state features and a 5-tick action
sequence, predict the canonical state 5 ticks ahead? Do copy, linear, and MLP
baselines learn action consequences, and how does the learned model generalize
to unseen wind and target-velocity combinations (shift split)?

## Pilot (disclosed)

Pilot validation seeds: train `700150–700179` (30 episodes), test
`700180–700191` (12 episodes), shift `700192–700203` (12 episodes); formal
seeds `710150–710203` were not inspected before this pre-registration. Four
drones; 100×100 plane; dt 0.05; 300 ticks/episode; collision radius 1.0;
stationary/moving targets with target velocities drawn from training values;
winds/target velocities cycle over 5 training winds `{(0,0), (±0.2,0),
(0,±0.2)}` and 3 training target velocities `{(0,0), (0.6,0), (0.3,0.3)}`.
Shift uses unseen winds `{(0.4,0.4), (-0.4,0.4)}` and target velocities
`{(1.2,0), (-0.6,0.3)}`. Actions are seeded uniform `[-1,1]` per drone/tick.
State features are 42 canonical-derived values (per-drone position, velocity,
battery, alive; target positions; target velocities; wind); each sample
concatenates the 5-tick action sequence (5 × 4 × 2 = 40) → 82 input features;
target is the 42-feature state 5 ticks ahead. Pilot 9.1 s.

| Split | Method | MSE | MAE | Cosine | MSE 95% CI |
|---|---|---:|---:|---:|---|
| test | copy | 0.00090216 | 0.01043432 | 0.99872142 | [0.00086134, 0.00094072] |
| test | linear | **0.00058218** | **0.00280178** | **0.99928136** | [0.00052282, 0.00064052] |
| test | mlp | 0.03001082 | 0.12798704 | 0.96124528 | [0.02943263, 0.03065710] |
| shift | copy | 0.00254056 | 0.01286542 | 0.99782277 | [0.00225916, 0.00288584] |
| shift | linear | 0.00282351 | **0.00550188** | **0.99785265** | [0.00247562, 0.00321066] |
| shift | mlp | 0.22777530 | 0.37231829 | 0.92302232 | [0.22463296, 0.23121200] |

Pilot rows: train 8,850 / test 3,540 / shift 3,540. Action sensitivity (mean
|prediction difference| when the action block is zeroed): copy 0.0, linear
0.009794, MLP 0.015570. Linear test MSE ratio 0.6453 vs copy; linear test
cosine +0.000560 vs copy. On shift linear improves MAE and cosine vs copy but
has higher MSE due to rare boundary/event errors. Pilot replay test seed
700180: 300 actions, exact hash
`1d1090dd026a095c3039caf43822b8620420a8ce3b166e0fccaa0de44419ff12`.
All seven pilot gates pass.

A smaller 80-tick validation pilot was linear-exact (MSE 3.5e-12, no
nonlinear boundary/event effects); we extended the horizon to 300 ticks on
validation seeds only before pre-registration to include boundary and event
dynamics. Formal seeds are fresh and formal design/gates are unchanged.

## Method

- New task contract `world.drone.control-dynamics.v1` (task-layer dataset
  wrapper over existing `DroneWorld`; no canonical state/physics change).
- State features 42: per drone `(x/width, y/height, vx/thrust_max,
  vy/thrust_max, battery/battery_capacity, alive)`, per target `(x/width,
  y/height)`, per target `(vx/thrust_max, vy/thrust_max)`, `(wind_x/thrust_max,
  wind_y/thrust_max)`.
- Input = current 42-state features + flattened 5-tick action sequence (40) =
  82; target = 42-state features 5 ticks ahead.
- Dataset: 30 train, 12 test, 12 shift episodes × 300 ticks; random uniform
  actions seeded by `(seed, 0x51F7)`; training/test cycle the same wind/target
  velocity distributions; shift uses unseen wind/target-velocity combinations;
  windows include only transitions without terminal success.
- Baselines: copy (current state), linear (OLS on intercept + input, no output
  clipping), MLP (StandardScaler + 64×64 MLPRegressor max_iter 300,
  random_state 0).
- Metrics: MSE, MAE, mean cosine with 200-sample bootstrap 95% CIs; action
  sensitivity via zeroing action block on test; replay hash for first test
  episode.
- Formal seeds: train `710150–710179`, test `710180–710191`, shift
  `710192–710203`.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 linear beats copy MSE | linear test MSE ≤ 0.80 × copy test MSE |
| H2 linear beats copy cosine | linear test cosine ≥ copy test cosine + 1e-4 |
| H3 action conditioning | linear action sensitivity ≥ 1e-5 |
| H4 baselines finite | all copy/linear/MLP test and shift MSE/MAE/cosine finite |
| H5 shift linear beats copy MAE | linear shift MAE ≤ copy shift MAE |
| H6 replay/hash | exact (first test episode seed 710180) |
| H7 cost | rows/seeds/features/horizon/seconds reported |

## Freeze rule

- All gates pass: action-conditioned drone dynamics prediction task is valid;
  report positive task audit; no benchmark freeze.
- H1/H2/H3 fail: linear does not capture action-conditioned dynamics; report
  honestly and do not tune on formal seeds.
- H4 fail: model failure; report.
- H5 fail: shift extrapolation does not improve MAE; report honestly.
- H6/H7 fail: determinism/reporting issue; fix before interpreting.
- Do not tune horizon, episode ticks, action distribution, winds/target
  velocities, splits, baselines, gates, or formal seeds on test.

## Do not

- Change canonical state/physics/collision/replay or frozen `drone-v0.1`.
- Add hidden state, new mechanics, or dependencies.
- Freeze a benchmark or mix drone/factory scores.
