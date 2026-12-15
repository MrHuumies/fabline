# Task card — drone cost-aware report precision

- **Task ID:** `world.drone.report-precision.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0202); learned reporter matches oracle; no
  benchmark freeze
- **World:** `drone` world #2 (2D point-mass, moving/bouncing targets)
- **Owner:** FABLINE
- **Date:** 2026-12-15
- **RFC:** [`0047-drone-report-channel.md`](../rfcs/0047-drone-report-channel.md),
  [`0048-drone-moving-targets.md`](../rfcs/0048-drone-moving-targets.md)
- **ADR:** [`0080-drone-report-precision.md`](../decisions/0080-drone-report-precision.md),
  [`0079-drone-bouncing-report.md`](../decisions/0079-drone-bouncing-report.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

A scout can send a cheap position-only report or an expensive
position+velocity report. Far-start targets have not bounced yet, so
position-only is enough; near-boundary targets bounce before reporting, so the
blind needs velocity. The reporter chooses precision at send time against a
real cost tradeoff.

## Contract

- 2 drones; 100×100 plane; no obstacles; dt 0.05; max 800 steps; `kp=1.0`.
- Target speed 0.6; episode start near `(98, 50)` for even seeds, far
  `(60, 50)` for odd seeds; reflecting at bounds.
- Scout index 0 sees the target within 30; sends one report at first visibility.
- Report precision choice:
  - `position`: `(x, y, send_tick)`, cost **1.0**;
  - `state`: `(x, y, vx, vy, send_tick)`, cost **3.0**.
- Delivery delay 30 steps; blind has no target sensor.
- Blind: `BouncingLeadPolicy` for `state`; `BouncingStalePolicy` (initial
  velocity) for `position`.
- Net score = world score − report cost.
- Reporter observation: 29 features = scout base 8 + 16 rays + target x/y +
  target vx/vy + tick/max_steps.
- Success: both live drones within the target radius.
- Seeds: 110150–110169; one episode per seed.
- Precision choice is task-layer content; target velocity is canonical state.

## Baselines

| Policy | Rule |
|---|---|
| oracle | state iff target vx < 0 at report time |
| always-state | always send position+velocity, cost 3 |
| always-position | always send position only, cost 1 |
| learned | MLPClassifier reporter cloned from oracle labels |

## Results — 0202

| Policy | Net score | Success | Cost | State reports | Steps |
|---|---:|---:|---:|---:|---:|
| oracle | 8.3665 | 1.00 | 2.00 | 0.50 | 358.9 |
| always-state | 7.3665 | 1.00 | 3.00 | 1.00 | 358.9 |
| always-position | 4.3631 | 0.50 | 1.00 | 0.00 | 581.0 |
| **learned** | **8.3665** | **1.00** | **2.00** | **0.50** | **358.9** |

## Gates

| Gate | Threshold | 0202 |
|---|---|---|
| H1 oracle success | ≥0.80 | pass, 1.00 |
| H2 always-state success | ≥0.80 | pass, 1.00 |
| H3 always-position fails | ≤0.60 | pass, 0.50 |
| H4 learned success | ≥0.80 | pass, 1.00 |
| H5 learned beats always-state net | ≥ +0.50 | pass, +1.00 |
| H6 learned near oracle net | ≥ oracle −0.25 | pass, 0.00 gap |
| H7 one report | exactly 1 per episode | pass |
| H8 hidden at reset | 100% | pass, 20/20 |
| H9 replay/hash | exact | pass |
| H10 cost | rows/seconds/costs reported | pass |

## Known pitfalls

- **One start pair, one speed, one delay, one cost pair.** Not a general
  report-cost model.
- **The learned reporter learns a simple velocity-sign rule.** The 29-feature
  observation includes target velocity; saturation is expected.
- **Position-only fails near-boundary episodes.** It is only viable on the far
  pre-bounce class.
- **Costs are task-layer.** World score is unchanged; net score subtracts cost.
- **Replay reconstructs precision from actions/report metadata.** No new
  canonical engine.
- Not a benchmark; do not mix with factory scores.
- Do not tune costs, starts, speed, delay, classifier size, teacher episodes,
  observation features, controller gains, or seeds on test.

## Next

1. Noisy scout observations or multi-seed/start distribution for the reporter.
2. Report-cost vs precision tradeoff sweep.
3. Phase-aware observation or turning-point sweep.

## Version

`world.drone.report-precision.v1` / 0.1.0. Not a frozen benchmark.
