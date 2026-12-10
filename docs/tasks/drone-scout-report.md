# Task card — drone scout/follower one-report task

- **Task ID:** `world.drone.scout-report.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0183); learned receiver BC/DAgger 1.00 (0184);
  no learned reporter; no benchmark freeze
- **World:** `drone` world #2 (2D point-mass)
- **Owner:** FABLINE
- **Date:** 2026-12-09
- **RFC:** [`0047-drone-report-channel.md`](../rfcs/0047-drone-report-channel.md)
- **ADR:** [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md),
  [`0075-drone-scout-report.md`](../decisions/0075-drone-scout-report.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

Two drones must reach one shared target. The scout has a target sensor; the
blind follower does not. The scout sends one report with the target position when
it first sees the target. The follower uses the report to home.

## Contract

- 2 drones; 100×100 plane; dt 0.05; max 2,500 steps.
- Shared target `(82, 50)`; offset-gap wall (x=50, gap center 40, width 12).
- Scout index 0; blind index 1.
- Scout target sensor range 30; blind target sensor disabled.
- 16 rays per drone.
- Per-drone local observation: 28 features = own 8 + 16 rays + role flag +
  report flag + report target offset (2).
- Action: per-drone continuous thrust in `[-1, 1]^2`, clipped.
- Report: at most one message per episode; target position; no delay/noise.
- Success: both live drones within the shared target radius.
- Seeds: 110150–110169; one episode per seed.
- Report is task-layer content, not canonical state.

## Baselines

| Baseline | Rule |
|---|---|
| hover | zero thrust |
| random | seeded uniform thrust, per drone |
| scout_no_report | scripted scout + blind search, no report |
| scout_report | scripted scout + one report to blind |

## Results — 0183

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 53.23 | 0 |
| random | -0.1343 | 0.00 | 0.75 | 2141.0 | 72.23 | 0 |
| scout_no_report | 0.3073 | 0.00 | 0.00 | 2500.0 | 9.77 | 0 |
| **scout_report** | **10.3700** | **1.00** | **0.00** | **448.6** | **0.91** | **1** |

## Gates

| Gate | Threshold | 0183 |
|---|---|---|
| H1 report success | report ≥0.80 | pass, 1.00 |
| H2 report gap | report ≥ no-report +0.50 | pass, +1.00 |
| H3 no-report not trivial | no-report ≤0.20 | pass, 0.00 |
| H4 one report | exactly 1 per episode | pass, 1.00 |
| H5 targets hidden at reset | 100% | pass, 1.00 |
| H6 replay/hash | exact | pass |
| H7 cost | seeds/steps/rays/reports reported | pass |

## Learned receiver (0184)

A 64×64 MLP on the blind 28-feature observation reaches **1.00** BC, matching the
scripted teacher; two DAgger rounds also reach 1.00. The receiver is saturated;
the scout and report channel remain scripted. See
[`experiments/0184-drone-report-bc`](../experiments/0184-drone-report-bc/summary.md).

## Known pitfalls

- **One message, one direction, one target.** Not general communication.
- **No delay, noise, bandwidth, or packet loss.**
- **The learned receiver is saturated.** BC is already 1.00; DAgger adds no
  gain.
- **No learned reporter.** The scout sends on first visibility.
- **The scout and follower roles are fixed.** No role assignment.
- **The report is not canonical state.** Replay reconstructs it from visibility
  and actions.
- Not a benchmark; do not mix with factory scores.
- Do not tune report range, target, starts, wall/gap, rays, gains, or seeds on
  test.

## Next

1. Partial-coordinate report is 0185: target x only; 1.00 vs 0.00.
2. Learned partial receiver is 0186: BC 0.00 → DAgger 1.00.
3. Noisy partial report is 0187: band 1.00 vs single 0.65.
4. Multi-report or broadcast protocol only with a new RFC.

## Version

`world.drone.scout-report.v1` / 0.1.0. Not a frozen benchmark.
