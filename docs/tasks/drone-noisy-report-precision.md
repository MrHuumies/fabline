# Task card — drone noisy partial-observation report precision

- **Task ID:** `world.drone.noisy-report-precision.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0203); learned cost-aware reporter works
  under noisy position-only decision view; no benchmark freeze
- **World:** `drone` world #2 (2D point-mass, bouncing target)
- **Owner:** FABLINE
- **Date:** 2026-12-15
- **RFC:** [`0047-drone-report-channel.md`](../rfcs/0047-drone-report-channel.md),
  [`0048-drone-moving-targets.md`](../rfcs/0048-drone-moving-targets.md)
- **ADR:** [`0081-drone-noisy-report-precision.md`](../decisions/0081-drone-noisy-report-precision.md),
  [`0080-drone-report-precision.md`](../decisions/0080-drone-report-precision.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

A scout must choose between a cheap position-only report and an expensive
position+velocity report from a noisy, position-only decision view with no
direct velocity measurement. Multiple starts split pre-bounce episodes (where
position-only suffices) from post-bounce episodes (where velocity is needed).
The reporter trades report cost against the risk of a stale prediction.

## Contract

- 2 drones; 100×100 plane; no obstacles; dt 0.05; max 800 steps; `kp=1.0`.
- Target speed 0.6; starts x in `{60, 96, 98, 99}` by `seed % 4`, y=50;
  reflecting at bounds.
- Scout index 0 sees the target within 30; sends one report at first
  visibility.
- Precision choice at send time:
  - `position`: `(x, y, send_tick)`, cost **1.0**;
  - `state`: `(x, y, vx, vy, send_tick)`, cost **3.0**.
- Selected payload is generated from canonical target state at send time;
  noise affects the reporter's decision observation only.
- Delivery delay 30 steps; blind has no target sensor.
- Blind: `BouncingLeadPolicy` for `state`; `BouncingStalePolicy` (initial
  velocity) for `position`.
- Reporter decision observation: 25 features = scout own 6 (x, y, vx, vy,
  battery, alive; target-relative world features omitted) + 16 rays + noisy
  target x/y + tick/max_steps. Target velocity is not observed.
- Observation noise: per-episode deterministic uniform `[-1.0, 1.0]` on target
  x/y from `numpy.random.default_rng([seed, 9203])`.
- Net score = world score − report cost.
- Success: both live drones within the target radius.
- Seeds: 110150–110169; one episode per seed. Starts split 10 pre / 10 post.
- Precision choice is task-layer content; target velocity is canonical state.

## Baselines

| Policy | Rule |
|---|---|
| oracle | state iff target vx < 0 at report time |
| always-state | always send position+velocity, cost 3 |
| always-position | always send position only, cost 1 |
| learned | cost-aware MLP: state iff predicted post-bounce probability ≥ 0.20 |

## Results — 0203

| Policy | Net score | Success | Cost | State reports | Steps |
|---|---:|---:|---:|---:|---:|
| oracle | 8.4126 | 1.00 | 2.00 | 0.50 | 348.4 |
| always-state | 7.4126 | 1.00 | 3.00 | 1.00 | 348.4 |
| always-position | 4.4080 | 0.50 | 1.00 | 0.00 | 569.0 |
| **learned** | **8.3126** | **1.00** | **2.10** | **0.55** | **348.4** |

## Gates

| Gate | Threshold | 0203 |
|---|---|---|
| H1 oracle success | ≥0.80 | pass, 1.00 |
| H2 always-state success | ≥0.80 | pass, 1.00 |
| H3 always-position fails | ≤0.60 | pass, 0.50 |
| H4 learned success | ≥0.90 | pass, 1.00 |
| H5 learned beats always-state net | ≥ +0.50 | pass, +0.90 |
| H6 learned near oracle net | ≥ oracle −0.30 | pass, −0.10 |
| H7 one report | exactly 1 per episode | pass |
| H8 hidden at reset | 100% | pass, 20/20 |
| H9 replay/hash | exact | pass |
| H10 cost | rows/seconds/costs reported | pass |

## Known pitfalls

- **Noise affects only the decision view.** Payloads use canonical state; this
  isolates reporter decisions from controller noise.
- **Decision threshold is cost-sensitive.** Argmax threshold 0.5 can miss a
  post-bounce episode; payoff-derived p ≥ 0.20 avoids that at a small extra
  report cost.
- **One start set, noise level, threshold, speed, delay, and cost pair.**
  Not a general noisy-report model.
- **The learned reporter sends one extra state report.** Average cost is 2.10
  vs oracle 2.00; net is 0.10 below oracle.
- **Noise is deterministic per episode.** Replay is exact without new world
  state or a new engine.
- Not a benchmark; do not mix with factory scores.
- Do not tune noise bound, starts, threshold, costs, speed, delay, classifier
  size, teacher episodes, observation features, controller gains, or seeds on
  test.

## Next

1. Noise sweep to locate the cost-advantage boundary.
2. Report-cost vs precision sweep or history-based reporter.
3. Phase-aware observation or turning-point sweep.

## Version

`world.drone.noisy-report-precision.v1` / 0.1.0. Not a frozen benchmark.
