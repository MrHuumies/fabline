# Experiment 0237 — Delay-augmented DAgger for moving-formation policy

- **Status:** preregistered
- **Date:** 2026-12-21
- **Type:** world #2 / moving-formation delay-augmented DAgger
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_delay_coverage.py`
- **CLI:** `python -m fabline drone-moving-formation-delay-coverage`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0053, RFC 0052, RFC 0048, RFC 0046, ADR 0067, ADR 0108,
  ADR 0114, ADR 0115–0120, experiments 0225, 0228–0231, 0236

## Question

Can delay-augmented DAgger train a shared 17-feature local-view policy that is
robust across moving-formation actuation delays through 20, transfers to
held-out interpolation delays, and outperforms delay-augmented BC without
losing zero-delay behavior, canonical collision safety, or formation/corridor
constraints? Does it recover the 0236 local DAgger delay-15/20 failures?

## Pilot (disclosed)

Pilot eval seeds `600150–600169`; formal seeds `610150–610169` were not
inspected before this pre-registration. RFC 0053 FIFO queue semantics as in
0236. Task `world.drone.moving-formation.v1` default geometry/velocity
unchanged; clean control 20 teacher + 2 × 20 DAgger episodes seeds
31000/32000/33000 (rows 30,000 → 176,500). Delay-augmented training: 50
teacher + 2 × 50 DAgger episodes cycling training delays `{0,2,8,12,20}` (10
episodes per delay per round; rows 74,580 → 368,672), same 17-feature local
view, sensor range 60, shared 64×64 MLP max_iter 300. Pilot 711.5 s.

Evaluation delays `{0,1,2,3,5,8,10,12,15,20,25,30}`; held-out interpolation
delays are `{1,3,5,10,15}` (not in training), extrapolation `25/30`.

| Delay | Teacher | Control | Delayed BC | Delayed DAgger | Coll | Viol | Min sep | Peak rad |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.00 | 1.00 | 0.95 | **1.00** | 0.00 | 0.00 | 9.61 | 10.11 |
| 1 | 1.00 | 1.00 | 0.95 | **1.00** | 0.00 | 0.00 | 9.63 | 10.13 |
| 2 | 1.00 | 1.00 | 0.95 | **1.00** | 0.00 | 0.00 | 9.66 | 10.15 |
| 3 | 1.00 | 1.00 | 0.85 | **1.00** | 0.00 | 0.00 | 9.68 | 10.17 |
| 5 | 1.00 | 1.00 | 0.70 | **1.00** | 0.00 | 0.00 | 9.72 | 10.20 |
| 8 | 1.00 | 1.00 | 0.65 | **1.00** | 0.00 | 0.00 | 9.80 | 10.25 |
| 10 | 1.00 | 1.00 | 0.55 | **1.00** | 0.00 | 0.00 | 9.85 | 10.27 |
| 12 | 1.00 | 1.00 | 0.20 | **1.00** | 0.00 | 0.00 | 9.87 | 10.29 |
| 15 | 1.00 | 1.00 | 0.05 | **1.00** | 0.00 | 0.00 | 9.88 | 10.33 |
| 20 | 1.00 | 0.95 | 0.00 | **1.00** | 0.00 | 0.00 | 9.84 | 10.31 |
| 25 | 1.00 | 0.00 | 0.00 | 0.00 | 0.70 | 0.90 | 0.88 | 15.77 |
| 30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.90 | 1.00 | 0.67 | 20.55 |

Pilot summary: delayed DAgger robust mean (delays ≤20) 1.0000 vs control
0.9950 vs delayed BC 0.5850; delayed high-delay mean (15,20) 1.0000 vs control
0.9750; delayed all-delay mean 0.8333 vs delayed BC 0.4875. Teacher 1.00 / 0
collisions / 0 violations through delay 25 (delay 25 min sep 9.86 / peak 10.99),
breaks at 30 (0.00 / collisions 0.15 / violations 1.00 / peak 13.11).
Independent PD 0.00 / collisions 1.00 at all delays. Delayed BC is strong at
low delays (0.95 at 0–2) but falls to 0.00 by delay 20; delayed DAgger stays
1.00 through delay 20 and fails at 25–30. Pilot replay delayed DAgger delay 20
seed 600150: 367 actions, exact hash
`eb03b701d5cf4c0a78152db3303d137c9d0127c2715a5bdcff345b7c6adce158`.

Pilot gate note: an exploratory gate comparing high-delay performance against
control +0.20 was not usable because control already averaged 0.975 at high
delays, and zero-delay BC was expected weak but delay-augmented BC is strong
there. Before formal pre-registration, final gates were therefore defined
around the observed baseline behavior (BC failure at max robust delay,
absolute high-delay DAgger floor, and DAgger-over-BC across robust delays).
Under these final pre-registered gates the pilot passes all 12; formal seeds
are fresh and untouched.

## Method

- Task contract `world.drone.moving-formation.v1` unchanged from 0231/0232:
  moving targets translate at constant velocity (RFC 0048); task-layer
  formation radius ≤11.0 and corridor band ±20 checked every tick including
  reset; canonical collision radius 1.0; task success = world success and no
  violation.
- RFC 0053 deterministic queue `delay_steps` per-drone as in 0236, applied in
  both data collection and evaluation; no canonical state/RNG changes; applied
  actions recorded in `DroneReplay` with delay metadata.
- Control: clean delay-0 17-feature local BC/DAgger, 20 teacher + 2 × 20 DAgger
  episodes seeds 31000/32000/33000.
- Delay-augmented: 50 teacher + 2 × 50 DAgger episodes cycling training delays
  `{0,2,8,12,20}` (10 episodes/delay/round), same architecture/seed blocks;
  teacher labels requested action, student actions pass through the delay queue.
- Evaluate teacher, independent PD, control DAgger, delayed BC, and delayed
  DAgger on fresh seeds 610150–610169 at all 12 delays; replay delayed DAgger
  at delay 20 seed 610150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher zero delay | teacher task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent zero delay fails | independent task ≤0.20, collisions ≥0.80 |
| H3 control zero delay works | control DAgger task ≥0.80, collisions ≤0.05, violations ≤0.05 |
| H4 delayed BC max robust delay fails | delayed BC task at delay 20 ≤0.20 |
| H5 teacher robust through delay 20 | every delay ≤20 teacher task ≥0.80, collisions ≤0.05, violations ≤0.05 |
| H6 teacher max-delay breaks | delay 30 teacher task ≤0.20 |
| H7 delayed DAgger robust through delay 20 | every delay ≤20 delayed DAgger task ≥0.80, collisions ≤0.05, violations ≤0.05 |
| H8 held-out delay transfer | every held-out delay `{1,3,5,10,15}` delayed DAgger task ≥0.80, collisions ≤0.05, violations ≤0.05 |
| H9 delayed DAgger high-delay floor | mean delayed DAgger success at delays `{15,20}` ≥0.90 |
| H10 delayed DAgger over BC | mean delayed DAgger success over delays ≤20 ≥ mean delayed BC +0.40 |
| H11 replay/hash | exact (delayed DAgger delay 20 seed 610150) |
| H12 cost | rows/seeds/delays/seconds reported |

## Freeze rule

- All gates pass: delay-augmented DAgger recovers robust moving-formation
  control through delay 20 and transfers to held-out interpolation delays; no
  benchmark freeze.
- H7/H8/H9/H10 fail: delay recovery claim differs; report honestly without
  test tuning.
- H1/H2/H3/H5/H6 fail: task/control/teacher reference invalid; report.
- H4 fail: delayed BC unexpectedly robust at delay 20; report.
- H11/H12 fail: determinism/reporting issue; fix before interpreting.
- Do not tune delays, training schedule, budgets, features, gates, or formal
  seeds on test; do not retune 0231–0236.

## Do not

- Change canonical state/physics/collision or frozen `drone-v0.1`.
- Add hidden queue state outside config/metadata; no global RNG.
- Freeze a benchmark or mix drone/factory scores.
