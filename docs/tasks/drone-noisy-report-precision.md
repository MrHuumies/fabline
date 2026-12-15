# Task card — drone noisy partial-observation report precision

- **Task ID:** `world.drone.noisy-report-precision.v1`
- **Version:** 0.1.3
- **Status:** task audit positive (0203) with geometry-leak caveat (0204);
  leak-free threshold tradeoff + mixed 16-seed validation calibration (0205);
  N=256 full-cutoff calibration stable and beats fixed 0.20 (0206); no
  benchmark freeze
- **World:** `drone` world #2 (2D point-mass, bouncing target)
- **Owner:** FABLINE
- **Date:** 2026-12-15
- **RFC:** [`0047-drone-report-channel.md`](../rfcs/0047-drone-report-channel.md),
  [`0048-drone-moving-targets.md`](../rfcs/0048-drone-moving-targets.md)
- **ADR:** [`0084-drone-validation-calibration.md`](../decisions/0084-drone-validation-calibration.md),
  [`0083-drone-leak-free-threshold-sweep.md`](../decisions/0083-drone-leak-free-threshold-sweep.md),
  [`0082-drone-noisy-report-leak-sweep.md`](../decisions/0082-drone-noisy-report-leak-sweep.md),
  [`0081-drone-noisy-report-precision.md`](../decisions/0081-drone-noisy-report-precision.md),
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

## Geometry-leak audit and leak-free sweep — 0204

The 25-feature 0203 view includes scout own x/y; reports fire at fixed range
30, so scout position + tick reconstructs target position. At noise 10.0 the
full view and a `scout_only` control with noisy target x/y removed both score
net 8.3126 / success 1.00 / cost 2.10 / state reports 0.55. The leak-free
3-feature view (noisy target x/y + tick) scores net 7.1115 / success 0.90 /
cost 2.30 / state reports 0.65, below always-state 7.4126. Leak-free net falls
from 8.1126 at noise 0.0–1.0 to 6.9112 at noise 12.0 (success 1.00 → 0.85).
All twelve 0204 gates pass; no benchmark freeze.

## Threshold sweep and calibration — 0205

On the leak-free view, fixed threshold 0.20 is over-cautious at low noise and
under-confident at high noise. At noise 0, threshold 0.3 matches oracle 8.4126
/ success 1.00 while 0.05 gives 7.9126; at noise 12, 0.05 gives 7.5121 /
success 0.95 while 0.3 gives 7.0112 / 0.85. Validation calibration on 16 seeds
is mixed: it picks 0.7 at noise 0 (oracle) and 0.05 at noise 10–12 (beats
fixed 0.20 by +0.40/+0.60), but loses 0.70 net at noise 1–2 and drops to 6.8111
at noise 5. All twelve 0205 gates pass; no benchmark freeze.

## Validation-size + cutoff calibration — 0206

On fresh test seeds 120150–120169, a 256-seed validation block with full-cutoff
selection never scores below fixed threshold 0.20, matches oracle at noise 0
(8.4059), gains +0.40/+0.80 at noise 10/12, and raises average net from 7.8342
to 8.0345. Worst-noise net is 7.9059 vs 7.1048 for N=16. Coarse-grid N=256 caps
at 7.5054 at noise 12 vs full cutoff 7.9059. Mid-noise cost remains 2.3–2.5 vs
oracle 2.0. All twelve 0206 gates pass; no benchmark freeze.

## Known pitfalls

- **The 0203 full view has a geometry leak.** Scout own position + tick
  reconstructs target position at the fixed report range; use the leak-free
  3-feature view for noise claims.
- **No single decision threshold spans noise.** High thresholds waste cost at
  low noise; low thresholds miss post-bounce episodes at high noise. A 16-seed
  validation split is too unstable to calibrate thresholds reliably.
- **Calibration needs size and cutoff resolution.** N=64 still dips at noise 7;
  coarse grids cap high-noise performance. N=256 full-cutoff is stable but
  still over-cautious at mid noise (cost 2.3–2.5 vs oracle 2.0).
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

1. Probability calibration or cost-aware posterior decision to close the
   mid-noise cost gap.
2. History-based reporter (frame stack / GRU) or cost-ratio sweep on the
   leak-free view.
3. Phase-aware observation or turning-point sweep.

## Version

`world.drone.noisy-report-precision.v1` / 0.1.3. Not a frozen benchmark.
