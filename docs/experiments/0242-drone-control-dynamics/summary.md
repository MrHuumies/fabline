# Experiment 0242 — Action-conditioned drone control-dynamics prediction

- **Status:** complete (**positive task audit**: all 7 gates pass; linear beats
  copy on test MSE/cosine and uses actions, but the task is linear-saturated
  in-distribution and MLP is much worse; shift linear MAE/cosine beat copy
  while MSE is tied/slightly worse; no retuning; no benchmark freeze; frozen
  `drone-v0.1` untouched)
- **Date:** 2026-12-23
- **Type:** world #2 / action-conditioned control-dynamics prediction task audit
- **Task:** `world.drone.control-dynamics.v1`
- **Code:** `src/fabline/harness/drone_control_dynamics.py`
- **CLI:** `python -m fabline drone-control-dynamics`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0048, RFC 0050, ADR 0067, ADR 0108, ADR 0115,
  ADR 0118, ADR 0124, ADR 0125, ADR 0126, experiments 0231–0241

## Result in one paragraph

**The action-conditioned drone dynamics task is valid and action-sensitive,
but linear regression nearly solves the in-distribution prediction and MLP is
much worse.** On fresh formal splits (train seeds 710150–710179, test
710180–710191, shift 710192–710203; 8,850/3,540/3,540 rows), linear test MSE
is **0.000164** vs copy **0.000896** (ratio **0.183**, 81.7% lower; 95% CI
`[0.000134, 0.000198]` vs `[0.000860, 0.000934]`) and test cosine is
**0.999780** vs copy **0.998745** (+0.001035); linear MAE is 0.002606 vs
0.010464. Action sensitivity (mean prediction difference when action block is
zeroed) is **0.009892** for linear (copy 0.0, MLP 0.016530). MLP is weaker
than copy on test (MSE 0.032664, MAE 0.135058, cosine 0.957188). On the
unseen wind/target-velocity shift split, linear improves MAE (0.008016 vs copy
0.013040) and cosine (0.997732 vs 0.997567), but MSE is slightly worse
(0.002871 vs 0.002848) because rare boundary/event errors dominate squared
error; MLP remains weak (shift MSE 0.190085, cosine 0.919037). All 7 gates
pass; replay exact (test seed 710180, 300 actions, hash
`cb3aacf059d5f65f571ef2507dca9a49c60b18410eaf16fd84a5efb5433e0c68`);
`positive = true`; no retuning; frozen `drone-v0.1` untouched; no benchmark
freeze.

## Pilot (disclosed)

Pilot validation splits: train `700150–700179`, test `700180–700191`, shift
`700192–700203`; formal seeds were not inspected before pre-registration.
Four drones; 100×100 plane; dt 0.05; 300 ticks/episode; collision radius 1.0;
no obstacles; random uniform actions seeded by `(seed, 0x51F7)`; training/test
cycle winds `{(0,0), (±0.2,0), (0,±0.2)}` and target velocities `{(0,0),
(0.6,0), (0.3,0.3)}`; shift uses unseen winds `{(0.4,0.4), (-0.4,0.4)}` and
target velocities `{(1.2,0), (-0.6,0.3)}`. State features 42 + 5-tick actions
40 = 82 input features; target = 42-state features 5 ticks ahead.

An initial 80-tick validation pilot was linear-exact (test MSE 3.5e-12, no
nonlinear boundary/event effects); we extended the horizon to 300 ticks on
validation seeds only before pre-registration to include boundary and event
dynamics. Final pilot 9.1 s:

| Split | Method | MSE | MAE | Cosine | MSE 95% CI |
|---|---|---:|---:|---:|---|
| test | copy | 0.00090216 | 0.01043432 | 0.99872142 | [0.00086134, 0.00094072] |
| test | linear | **0.00058218** | **0.00280178** | **0.99928136** | [0.00052282, 0.00064052] |
| test | mlp | 0.03001082 | 0.12798704 | 0.96124528 | [0.02943263, 0.03065710] |
| shift | copy | 0.00254056 | 0.01286542 | 0.99782277 | [0.00225916, 0.00288584] |
| shift | linear | 0.00282351 | **0.00550188** | **0.99785265** | [0.00247562, 0.00321066] |
| shift | mlp | 0.22777530 | 0.37231829 | 0.92302232 | [0.22463296, 0.23121200] |

Pilot rows: train 8,850 / test 3,540 / shift 3,540. Action sensitivity: copy
0.0, linear 0.009794, MLP 0.015570. Pilot replay test seed 700180: 300
actions, exact hash
`1d1090dd026a095c3039caf43822b8620420a8ce3b166e0fccaa0de44419ff12`.
All seven pilot gates pass. Formal design/gates unchanged and formal seeds
fresh.

## Method

- New task contract `world.drone.control-dynamics.v1`: task-layer dataset
  wrapper over existing `DroneWorld`; no canonical state/physics change.
- State features 42: per drone `(x/width, y/height, vx/thrust_max,
  vy/thrust_max, battery/battery_capacity, alive)`, per target `(x/width,
  y/height)`, per target velocity `(vx/thrust_max, vy/thrust_max)`,
  `(wind_x/thrust_max, wind_y/thrust_max)`.
- Input = current 42-state features + flattened 5-tick action sequence (40) =
  82; target = 42-state features 5 ticks ahead.
- Dataset: 30 train / 12 test / 12 shift episodes × 300 ticks; windows exclude
  transitions with terminal success. Train/test share wind/target-velocity
  distributions; shift uses unseen wind/target-velocity combinations.
- Baselines: copy (current state), linear (OLS on intercept + input, no output
  clipping), MLP (StandardScaler + 64×64 MLPRegressor max_iter 300,
  random_state 0).
- Metrics: MSE, MAE, mean cosine with 200-sample bootstrap 95% CIs; action
  sensitivity by zeroing the action block on test; exact replay on first test
  episode.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 710150–710203)

Rows: train 8,850 (30 episodes), test 3,540 (12 episodes), shift 3,540 (12
episodes); features 42 state + 40 action = 82; 7.6 s. Replay exact: first test
episode seed 710180, 300 actions, hash
`cb3aacf059d5f65f571ef2507dca9a49c60b18410eaf16fd84a5efb5433e0c68`.

| Split | Method | MSE | MAE | Cosine | MSE 95% CI |
|---|---|---:|---:|---:|---|
| test | copy | 0.00089588 | 0.01046422 | 0.99874482 | [0.00086036, 0.00093384] |
| test | linear | **0.00016418** | **0.00260607** | **0.99977993** | [0.00013377, 0.00019780] |
| test | mlp | 0.03266415 | 0.13505799 | 0.95718805 | [0.03229221, 0.03303685] |
| shift | copy | 0.00284767 | 0.01303964 | 0.99756742 | [0.00254186, 0.00315967] |
| shift | linear | 0.00287097 | **0.00801572** | **0.99773166** | [0.00244740, 0.00325988] |
| shift | mlp | 0.19008461 | 0.34900287 | 0.91903711 | [0.18777692, 0.19221839] |

- Linear test MSE ratio vs copy **0.1833** (threshold ≤0.80); test cosine
  +0.001035 (threshold ≥+0.0001); action sensitivity 0.009892 (threshold
  ≥1e-5); copy sensitivity 0.0; MLP sensitivity 0.016530.
- Shift: linear MAE 0.008016 ≤ copy 0.013040 (H5 pass); linear MSE 0.002871
  vs copy 0.002848 (slightly worse) and cosine +0.000164 better.
- All copy/linear/MLP test/shift metrics finite (H4 pass).
- `positive = true`; no gates lowered; no retuning; no benchmark freeze.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 linear beats copy MSE | linear test MSE ≤0.80 × copy test MSE | pass, 0.000164 vs 0.000896 (ratio 0.183) |
| H2 linear beats copy cosine | linear test cosine ≥ copy +1e-4 | pass, 0.999780 vs 0.998745 (+0.001035) |
| H3 action conditioning | linear action sensitivity ≥1e-5 | pass, 0.009892 (copy 0.0) |
| H4 baselines finite | all test/shift MSE/MAE/cosine finite | pass |
| H5 shift linear beats copy MAE | linear shift MAE ≤ copy shift MAE | pass, 0.008016 vs 0.013040 |
| H6 replay/hash | exact (first test seed 710180) | pass |
| H7 cost | rows/seeds/features/horizon/seconds reported | pass |

`positive = true`; no benchmark freeze.

## Interpretation

- **Task is valid and action-conditioned.** Linear clearly beats copy on test
  MSE/MAE/cosine and changes predictions when the action block is zeroed; copy
  ignores actions and has zero sensitivity.
- **The in-distribution dynamics are linear-saturated.** The physics is
  piecewise linear with drag/wind/target velocity, so OLS fits the regular
  windows almost exactly; MLP is much worse under the shared 64×64/300 budget.
  This is a negative result for neural world-model advantage, not a failure of
  action conditioning.
- **Shift is mixed.** Unseen wind/target-velocity combinations keep linear MAE
  and cosine better than copy, but rare boundary/target-bounce/event errors
  make linear shift MSE slightly worse than copy. Report both; do not claim
  linear shift MSE superiority.
- **A saturated task, not a planner.** This is a prediction/coverage task; a
  good next-state model is not a controller or planner. No benchmark freeze.
- **Outside frozen benchmark.** `drone-v0.1` untouched.

## Next

1. Report positive action-conditioned dynamics task audit and linear
   saturation; do not retune 0242.
2. Event-focused or nonlinear dynamics (obstacles/collisions/longer rollout)
   and offline flight-log control remain new pre-registrations.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-control-dynamics.md`](../../tasks/drone-control-dynamics.md)
- RFC: [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- ADR: [`../../decisions/0126-drone-control-dynamics.md`](../../decisions/0126-drone-control-dynamics.md)
- Raw results: `results/drone-control-dynamics/` (ignored)
