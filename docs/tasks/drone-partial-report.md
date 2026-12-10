# Task card — drone partial-coordinate report

- **Task ID:** `world.drone.partial-report.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0185); learned receiver positive with DAgger
  (0186: BC 0.00, DAgger 1.00); no learned reporter; no benchmark freeze
- **World:** `drone` world #2 (2D point-mass)
- **Owner:** FABLINE
- **Date:** 2026-12-10
- **RFC:** [`0047-drone-report-channel.md`](../rfcs/0047-drone-report-channel.md)
- **ADR:** [`0075-drone-scout-report.md`](../decisions/0075-drone-scout-report.md),
  [`0076-drone-partial-report.md`](../decisions/0076-drone-partial-report.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

A scout sees the shared target; a blind follower receives only the target x
coordinate. The follower must search the y line at that x to find the target.
Without the partial report, the follower fails.

## Contract

- 2 drones; 100×100 plane; dt 0.05; max 2,500 steps.
- Shared target `(82, 50)`; offset-gap wall; 16 rays per drone.
- Scout index 0 sees target within 30; blind index 1 has no target sensor.
- Report: one message, target **x only**, no delay/noise.
- Blind observation: 27 features = own 8 + 16 rays + role/report flags +
  reported x.
- Action: per-drone continuous thrust in `[-1, 1]^2`, clipped.
- Success: both live drones within the shared target radius.
- Seeds: 110150–110169; one episode per seed.
- Report is task-layer content, not canonical state.

## Baselines

| Baseline | Rule |
|---|---|
| hover | zero thrust |
| random | seeded uniform thrust, per drone |
| no report | scripted blind without a report |
| partial report | scripted blind searches y at reported x |
| receiver BC | MLP cloned from the scripted teacher |
| receiver DAgger | MLP trained on two DAgger rounds |

## Results — 0185

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 53.23 | 0 |
| random | -0.1343 | 0.00 | 0.75 | 2141.0 | 72.23 | 0 |
| no report | 0.3264 | 0.00 | 0.00 | 2500.0 | 7.07 | 0 |
| **partial report** | **10.3730** | **1.00** | **0.00** | **1380.4** | **0.49** | **1** |

## Results — 0186 (learned receiver)

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| teacher | 10.3730 | 1.00 | 0.00 | 1380.4 | 0.49 | 1 |
| receiver BC | 0.2713 | 0.00 | 1.00 | 2500.0 | 14.86 | 1 |
| **receiver DAgger** | **10.3730** | **1.00** | **0.00** | **1413.4** | **0.49** | **1** |

Rows: 27,809 teacher / 108,437 after two DAgger rounds; 540.3 s.

## Gates

| Gate | Threshold | 0185 | 0186 |
|---|---|---|---|
| H1 report success | report ≥0.80 | pass, 1.00 | teacher 1.00 |
| H2 report gap / BC | report ≥ no-report +0.50; BC ≤0.50 | pass, +1.00 | BC 0.00 |
| H3 no-report / DAgger | no-report ≤0.20; DAgger ≥0.80 | pass, 0.00 | DAgger 1.00 |
| H4 one report / DAgger gain | exactly 1; gain ≥0.30 | pass, 1.00 | +1.00 |
| H5 targets hidden / near teacher | 100%; ≥0.90 × teacher | pass, 1.00 | 1.00× |
| H6 replay/hash | exact | pass | pass |
| H7 cost | seeds/steps/rays/reports/rows reported | pass | pass |

## Known pitfalls

- **One scalar on one axis.** Not a general bandwidth-limited protocol.
- **The blind receives only x.** It must search y; no exact target position.
- **The scripted blind uses a fixed y sweep.** The learned receiver (0186) needs
  DAgger; BC fails because one frame cannot disambiguate the search phase.
- **The learned receiver is feed-forward and local.** It sees the reported x and
  16 rays, not the target.
- **One message, no delay/noise.**
- **The report is not canonical state.** Replay reconstructs it from visibility
  and actions.
- Not a benchmark; do not mix with factory scores.
- Do not tune report range/axis, search gain, target, starts, wall/gap, rays,
  seeds, MLP size, or DAgger budget on test.

## Next

1. Learned receiver for the noisy report.
2. Learned reporter with a report cost.
3. Moving-target delay task or a different delayed payload.
4. Multi-report or broadcast protocol only with a new RFC.

## Version

`world.drone.partial-report.v1` / 0.1.0. Not a frozen benchmark.
