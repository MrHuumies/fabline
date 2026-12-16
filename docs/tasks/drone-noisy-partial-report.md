# Task card — drone noisy partial-coordinate report

- **Task ID:** `world.drone.noisy-partial-report.v1`
- **Version:** 0.1.0
- **Status:** task audit positive (0187); feed-forward learned receiver mixed
  (0188); fixed-window GRU receiver positive (0189: BC 0.20 → DAgger 1.00); no
  selected for draft `drone-v0.1` scope (RFC 0051/ADR 0098); no benchmark
  freeze
- **World:** `drone` world #2 (2D point-mass)
- **Owner:** FABLINE
- **Date:** 2026-12-11
- **RFC:** [`0047-drone-report-channel.md`](../rfcs/0047-drone-report-channel.md)
- **ADR:** [`0098-drone-benchmark-scope.md`](../decisions/0098-drone-benchmark-scope.md),
  [`0076-drone-partial-report.md`](../decisions/0076-drone-partial-report.md),
  [`0077-drone-noisy-partial-report.md`](../decisions/0077-drone-noisy-partial-report.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

A scout sees the shared target; a blind follower receives only the target x
coordinate, corrupted by bounded uniform noise. The follower must search a band
of x lines to cover the noise. A single-line search sometimes misses; without
the report, the follower fails.

## Contract

- 2 drones; 100×100 plane; dt 0.05; max 6,000 steps.
- Shared target `(82, 50)`; offset-gap wall; 16 rays per drone.
- Scout index 0 sees target within 30; blind index 1 has no target sensor.
- Report: one message, target **x only**, `uniform(-1.8, +1.8)` noise from
  `default_rng([seed, 7919])`; no delay.
- Blind observation: 28 features = own 8 + 16 rays + role/report flags +
  reported x + noise bound / width.
- Action: per-drone continuous thrust in `[-1, 1]^2`, clipped.
- Success: both live drones within the shared target radius.
- Seeds: 110150–110169; one episode per seed.
- Report is task-layer content, not canonical state.

## Baselines

| Baseline | Rule |
|---|---|
| hover | zero thrust |
| random | seeded uniform thrust, per drone |
| no report | scripted band blind without a report |
| exact + band | exact report, band search |
| **noisy + band** | noisy report, band search at `report_x ± 1.8` |
| noisy + single | noisy report, single line at `report_x` |
| receiver BC | MLP cloned from the band teacher |
| receiver DAgger | MLP trained on three DAgger rounds |
| GRU BC | 12-step GRU cloned from the band teacher |
| GRU DAgger | 12-step GRU trained on two DAgger rounds |

## Results — 0187

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 6000.0 | 53.23 | 0 |
| random | 0.0148 | 0.00 | 0.95 | 3056.8 | 51.13 | 0 |
| exact + band | 10.3734 | 1.00 | 0.00 | 1099.1 | 0.43 | 1 |
| **noisy + band** | **10.3734** | **1.00** | **0.00** | **1067.6** | **0.43** | **1** |
| noisy + single | 6.8549 | 0.65 | 0.00 | 3001.9 | 3.04 | 1 |
| no report | 0.3264 | 0.00 | 0.00 | 6000.0 | 7.07 | 0 |

## Gates

| Gate | Threshold | 0187 |
|---|---|---|
| H1 band success | band ≥0.80 | pass, 1.00 |
| H2 report gap | band ≥ no-report +0.50 | pass, +1.00 |
| H3 no-report not trivial | no-report ≤0.20 | pass, 0.00 |
| H4 noise degrades single line | single ≤0.80 | pass, 0.65 |
| H5 band recovery | band ≥ single +0.20 | pass, +0.35 |
| H6 one report | exactly 1 per episode | pass, 1.00 |
| H7 targets hidden at reset | 100% | pass, 1.00 |
| H8 replay/hash | exact | pass |
| H9 cost | seeds/steps/rays/reports reported | pass |

## Results — 0188 (learned receiver)

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| teacher | 10.3734 | 1.00 | 0.00 | 1067.6 | 0.43 | 1 |
| receiver BC | 5.8225 | 0.55 | 0.45 | 3306.5 | 7.63 | 1 |
| receiver DAgger | 7.3479 | 0.70 | 0.00 | 3980.8 | 4.03 | 1 |

Rows: 21,870 teacher / 282,460 after three DAgger rounds; 1,685.3 s.

## Gates — 0188

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | pass, 1.00 |
| H2 BC not saturated | BC ≤0.60 | pass, 0.55 |
| H3 DAgger success | DAgger ≥0.80 | **fail**, 0.70 |
| H4 DAgger gain | DAgger ≥ BC +0.20 | **fail**, +0.15 |
| H5 near teacher score | DAgger ≥0.90 × teacher | **fail**, 0.71× |
| H6 one report | exactly 1 per episode | pass, 1.0 |
| H7 replay/hash | exact | pass |
| H8 cost | rows and seconds reported | pass |

The feed-forward line is closed at this budget; the GRU receiver (0189) is
positive.

## Results — 0189 (GRU receiver)

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| teacher | 10.3734 | 1.00 | 0.00 | 1067.6 | 0.43 | 1 |
| GRU BC | 2.2526 | 0.20 | 0.70 | 5024.1 | 17.51 | 1 |
| **GRU DAgger** | **10.3735** | **1.00** | **0.00** | **1518.7** | **0.42** | **1** |

Rows: 21,870 teacher / 155,982 after two DAgger rounds; 1,118.5 s.

## Gates — 0189

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | pass, 1.00 |
| H2 BC not saturated | GRU BC ≤0.60 | pass, 0.20 |
| H3 DAgger success | DAgger ≥0.80 | pass, 1.00 |
| H4 DAgger gain | DAgger ≥ BC +0.20 | pass, +0.80 |
| H5 near teacher score | DAgger ≥0.90 × teacher | pass, 1.00× |
| H6 one report | exactly 1 per episode | pass, 1.0 |
| H7 replay/hash | exact | pass |
| H8 cost | rows/params/seconds reported | pass |

The fixed-window GRU resolves the phase ambiguity that defeated the
feed-forward receiver.

## Known pitfalls

- **One noise model on one axis.** Uniform ±1.8 is not a general channel.
- **The band receiver knows the bound, not the realized noise.** It covers the
  full interval with three lines.
- **Line spacing is tied to target radius.** 1.8 < 2 × radius guarantees
  coverage; a larger bound needs more lines or a different search.
- **Delay is not tested.** The target is static; a delayed exact x is still
  exact.
- **The receiver is scripted in 0187.** The feed-forward learned receiver (0188)
  is mixed: BC 0.55, DAgger 0.70, far from the band teacher. The fixed-window
  GRU (0189) recovers 1.00 with two DAgger rounds; history is necessary at this
  budget.
- **The report is not canonical state.** Replay reconstructs it from visibility,
  seed, and actions.
- Not a benchmark; do not mix with factory scores.
- Do not tune noise bound, line spacing, search gain, target, starts, wall/gap,
  rays, MLP/GRU size, window, DAgger budget, or seeds on test.

## Next

1. Moving-target delay task or a different delayed payload, under a new
   pre-registration.
2. Learned reporter with a report cost.
3. A different recurrent policy or larger budget only with a new
   pre-registration.

## Version

`world.drone.noisy-partial-report.v1` / 0.1.0. Not a frozen benchmark.
