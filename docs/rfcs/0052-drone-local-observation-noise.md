# RFC 0052 — Drone local observation-noise contract

- **Status:** accepted; deterministic task-layer observation-noise contract for
  local policy training/evaluation; no canonical state change; no benchmark
  freeze
- **Date:** 2026-12-18
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0108, ADR 0112,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-formation-convoy.md), experiment 0228

## Summary

Define a deterministic, explicit observation-noise adapter for the 17-feature
shared local observation used by formation-convoy local policies. The noise is
derived from the episode seed and tick, applies additive Gaussian perturbation
scaled to physical units on continuous channels, and leaves binary channels
(`alive`, `visible`) untouched. It does not change canonical `DroneState`,
`DroneWorld.step`, collision physics, state hashes, or recorded action replay;
it is an observation/training wrapper used by experiment 0228.

## Motivation

The drone world has wind robustness (0177–0179), sensor-range sweeps
(0213/0214), and report-precision noise studies (0203–0206), but no local
control observation-noise contract. Policies that act on exact local features
may be brittle to small sensor errors; an explicit noise contract lets us map
that brittleness and compare clean-trained vs noise-augmented BC/DAgger without
hiding noise in the simulation or in a renderer.

## Contract

- Feature vector stays the existing 17-feature local view: 8 own features
  (normalized position, velocity, battery, alive, target offset) plus 3
  features per other drone (relative dx/dy, visibility) = 17.
- A configurable scalar `noise_scale >= 0.0` is expressed in world-position
  units. Per-channel standard deviations are:
  - own x / width, own y / height;
  - own vx / thrust_max, own vy / thrust_max;
  - battery / battery_capacity;
  - target offset dx/dy / scale where `scale = max(1, ||(width, height)||)`;
  - other-drone relative dx/dy / scale;
  - binary channels `alive` and each `visible` receive **zero** noise.
- At each tick, independent standard-normal noise for all drones × 17
  channels is drawn deterministically from
  `numpy.random.default_rng([episode_seed, tick, 0x5EED])`, multiplied by
  `noise_scale * per_channel_std`, and added to the continuous features.
  `noise_scale = 0.0` returns exact zero noise.
- No global RNG, no time-seeded behavior, no hidden mutable policy state: the
  same `(seed, tick, noise_scale)` gives the same noise array; the same state
  and noise gives the same policy action.
- Canonical world/config defaults and state hashes are unchanged. `DroneReplay`
  records applied actions; replaying actions with the same world config still
  reproduces the exact state hash. Noise parameters/levels and training/eval
  seed blocks are recorded in experiment reports and replay metadata.
- Task success remains world success (all four alive at targets) and no
  formation/corridor violation; observation noise is an evaluation/training
  condition, not a new canonical failure field.

## Test plan

- Unit tests: validation of noise levels; zero scale is exact zero; repeated
  calls with same seed/tick/scale match; binary channels have zero noise;
  constant model/policy actions are deterministic; noisy BC/DAgger smoke run
  produces expected schemas and exact replay hash.
- 0228 pilot/formal: clean 17-feature DAgger vs noise-augmented BC/DAgger on
  formation-convoy task across noise levels `{0, 0.02, 0.05, 0.1, 0.2}`;
  report task/world success, collisions, formation/corridor violations,
  minimum separation, peak formation radius, steps, score, replay exactness,
  and cost.
- Report negative/mixed results honestly; do not tune noise levels, training
  budgets, or gates on formal seeds.

## Implementation status (2026-12-18)

- 0228 formal: clean DAgger 1.00 at noise 0–0.02, 0.80 at 0.05, 0.05 at 0.10,
  0.00 at 0.20; clean BC 0.00 all levels. Noise-augmented 48-episode BC reaches
  0.90/0.85/0.80/0.55/0.45 and DAgger 0.50/0.50/0.55/0.55/0.60 across noise
  0–0.2, improving max-noise success from 0.00 to 0.45/0.60 but failing
  all-level robust gates (H7/H8) with remaining collisions/violations. Contract
  deterministic and replay exact; **mixed** result; no benchmark freeze.
- 0229 fixed 4-frame history stack under the same contract: negative/mixed;
  stack BC/DAgger task success 0.55/0.40, 0.50/0.40, 0.50/0.40, 0.50/0.40,
  0.30/0.60 across noise 0–0.2 vs single-frame 0.75/0.65, 0.90/0.65,
  0.85/0.65, 0.75/0.65, 0.60/0.70; stack formation violations 0.40–0.70; H3–H6
  fail (4/8 gates); history filtering closed negative at this budget.
- 0235 moving-formation noise robustness under the same contract: clean DAgger
  1.00 at noise 0–0.02/0.10, 0.95 at 0.05, 0.50 at 0.20; noisy DAgger
  0.75–0.80 with 0.15 collisions/0.10 violations all levels (H6 passes, H8
  fails); noisy BC 0.40–0.70 with violations up to 0.60 (H5/H7 fail); 7/10
  gates; mixed; no benchmark freeze.
- 0241 noise-augmented extrapolation-velocity coverage: noisy coverage lifts
  high-noise mean success from 0.00 to 0.88 and keeps default/fast at 1.00
  across noise 0–0.2, but vertical/reverse/slow held-out variants retain
  formation violations/collisions (vertical 0.30–0.45, reverse 0.15–0.20 plus
  noise-0.2 collision 0.10/min sep 0.85, slow 0.05–0.15) and clean transfer
  regresses (zero-noise mean 0.84 vs control 0.99); noisy BC high-noise mean
  0.12; H5/H7/H8 fail, 8/11 gates; mixed; no benchmark freeze.

## Kill or rescope if

- noise affects canonical state hashes or replay determinism;
- noise requires global RNG or hidden mutable state;
- task/baseline is invalid at zero noise;
- a benchmark freeze or frozen `drone-v0.1` change is implied.
