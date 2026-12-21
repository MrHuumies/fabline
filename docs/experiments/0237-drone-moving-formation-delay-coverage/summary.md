# Experiment 0237 — Delay-augmented DAgger for moving-formation policy

- **Status:** complete (**positive delay recovery + held-out transfer**: all 12
  gates pass; delay-augmented DAgger 1.00 task/world success / 0 collisions / 0
  violations on every delay 0–20 including held-out interpolation delays;
  robust mean 1.00 vs control 0.905 and delayed BC 0.46; no benchmark freeze;
  frozen `drone-v0.1` untouched)
- **Date:** 2026-12-21
- **Type:** world #2 / moving-formation delay-augmented DAgger
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_delay_coverage.py`
- **CLI:** `python -m fabline drone-moving-formation-delay-coverage`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0053, RFC 0052, RFC 0048, RFC 0046, ADR 0067, ADR 0108,
  ADR 0114, ADR 0115–0121, experiments 0225, 0228–0231, 0236

## Result in one paragraph

**Delay-augmented DAgger recovers moving-formation control through delay 20
and transfers to held-out interpolation delays.** On fresh seeds
610150–610169, delayed DAgger trained across delays `{0,2,8,12,20}` reaches
**1.00 task/world success / 0 collisions / 0 violations** at every evaluated
delay 0–20 (`0,1,2,3,5,8,10,12,15,20`), including all held-out interpolation
delays `{1,3,5,10,15}`, with min separation ≥9.62 and peak formation radius
≤10.39. Its mean success across delays ≤20 is **1.0000** vs clean control
**0.9050** and delayed BC **0.4600**; high-delay mean (15,20) is **1.0000** vs
control 0.8000; all-delay mean is 0.8375 vs delayed BC 0.3833. Clean control
degrades at delay 15 (0.80, 0.20 collisions) and delay 20 (0.80 task / 0.90
world, 0.10 collisions, 0.10 formation violations, peak 11.61) and fails at
25–30; delayed BC is strong at low delays (0.80–0.85) but falls to 0.00 at
delay 20 with 1.00 collisions/violations. Teacher stays 1.00 / 0 / 0 through
delay 25 (min sep 9.97 / peak 10.82) and breaks at 30 (0.00 / formation
violations 1.00 / peak 13.19). Delayed DAgger fails at delay 25 (0.05 task /
collisions 0.45 / violations 0.70) and 30 (0.00 / collisions 0.90 / violations
1.00), outside the pre-registered robust range. Independent PD fails all delays
(0.00 / collisions 1.00). All 12 gates pass; replay exact; frozen `drone-v0.1`
untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `600150–600169`; formal seeds `610150–610169` were not
inspected before pre-registration. RFC 0053 FIFO queue semantics as in 0236.
Task `world.drone.moving-formation.v1` default geometry/velocity unchanged;
clean control 20 teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000
(rows 30,000 → 176,500). Delay-augmented training: 50 teacher + 2 × 50 DAgger
episodes cycling training delays `{0,2,8,12,20}` (10 episodes/delay/round;
rows 74,580 → 368,672), same 17-feature local view, sensor range 60, shared
64×64 MLP max_iter 300. Pilot 711.5 s.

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
Independent PD 0.00 / collisions 1.00 all delays. Delayed BC is strong at low
delays (0.95 at 0–2) but falls to 0.00 by delay 20; delayed DAgger stays 1.00
through delay 20 and fails 25–30. Pilot replay delayed DAgger delay 20 seed
600150: 367 actions, exact hash
`eb03b701d5cf4c0a78152db3303d137c9d0127c2715a5bdcff345b7c6adce158`.

Pilot gate note: an exploratory gate comparing high-delay performance against
control +0.20 was unusable because control already averaged 0.975 at high
delays, and zero-delay BC was expected weak but delay-augmented BC is strong
there. Before formal pre-registration, final gates were defined around the
observed baseline behavior (BC failure at max robust delay, absolute high-delay
DAgger floor, DAgger-over-BC across robust delays). Under these final gates the
pilot passes all 12; formal seeds were fresh.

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

## Formal results (fresh seeds 610150–610169)

| Delay | Teacher | Control | Delayed BC | Delayed DAgger | Coll | Viol | Min sep | Peak rad | Steps | Score |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.00 | 0.95 | 0.80 | **1.00** | 0.00 | 0.00 | 9.62 | 9.97 | 380.2 | 10.2622 |
| 1 | 1.00 | 0.95 | 0.85 | **1.00** | 0.00 | 0.00 | 9.66 | 9.99 | 379.6 | 10.2622 |
| 2 | 1.00 | 0.95 | 0.80 | **1.00** | 0.00 | 0.00 | 9.70 | 10.01 | 378.9 | 10.2622 |
| 3 | 1.00 | 0.95 | 0.80 | **1.00** | 0.00 | 0.00 | 9.73 | 10.03 | 378.3 | 10.2622 |
| 5 | 1.00 | 0.95 | 0.55 | **1.00** | 0.00 | 0.00 | 9.79 | 10.07 | 377.0 | 10.2623 |
| 8 | 1.00 | 0.90 | 0.45 | **1.00** | 0.00 | 0.00 | 9.86 | 10.11 | 375.1 | 10.2624 |
| 10 | 1.00 | 0.90 | 0.20 | **1.00** | 0.00 | 0.00 | 9.91 | 10.13 | 373.8 | 10.2625 |
| 12 | 1.00 | 0.90 | 0.10 | **1.00** | 0.00 | 0.00 | 9.95 | 10.15 | 372.6 | 10.2627 |
| 15 | 1.00 | 0.80 | 0.05 | **1.00** | 0.00 | 0.00 | 10.00 | 10.19 | 370.5 | 10.2629 |
| 20 | 1.00 | 0.80 | 0.00 | **1.00** | 0.00 | 0.00 | 9.95 | 10.39 | 365.6 | 10.2632 |
| 25 | 1.00 | 0.00 | 0.00 | 0.05 | 0.45 | 0.70 | 0.86 | 17.39 | 1410.9 | 0.7489 |
| 30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.90 | 1.00 | 0.56 | 20.76 | 1471.2 | 0.2235 |

- **Teacher:** 1.00 task/world / 0 collisions / 0 violations through delay 25
  (delay 0 min sep 10.09 / peak 9.88; delay 25 min sep 9.97 / peak 10.82);
  delay 30 task 0.00 / collisions 0.00 / formation violations 1.00 / min sep
  1.02 / peak 13.19.
- **Control DAgger:** 0.95 at delays 0–5 (0.05 collisions, zero violations);
  0.90 at 8–12 (0.10 collisions); 0.80 at 15 (0.20 collisions); 0.80 task /
  0.90 world at 20 (0.10 collisions, 0.10 formation violations, min sep 0.96,
  peak 11.61); 0.00 at 25 (world 0.15, collisions 0.85, violations 0.95) and
  30 (collisions 0.85, violations 1.00).
- **Delayed BC:** 0.80–0.85 at delays 0–3 (collisions 0.15–0.20, violations
  0.15–0.20, min sep 0.00–0.01, peak ~20.36); 0.55 at 5 (collisions 0.45);
  0.45 at 8 (0.55 collisions); 0.20 at 10 (0.80 collisions); 0.10 at 12 (0.90
  collisions); 0.05 at 15 (0.95 collisions); 0.00 at 20–30 (collisions
  1.00; violations 0.70–1.00).
- **Delayed DAgger:** 1.00 task/world success / 0 collisions / 0 formation /
  0 corridor violations at every delay 0–20; min sep 9.62–10.00; peak formation
  radius 9.97–10.39; steps 365.6–380.2; score 10.2622–10.2632. At delay 25:
  task 0.05 / world 0.05 / collisions 0.45 / formation violations 0.70 / peak
  17.39; delay 30: 0.00 / collisions 0.90 / violations 1.00 / peak 20.76.
- **Independent PD:** 0.00 task/world / collisions 1.00 all delays (violations
  0.25–0.55).
- Summary: control robust mean (delays ≤20) 0.9050 vs delayed 1.0000 vs delayed
  BC 0.4600; high-delay mean (15,20) control 0.8000 vs delayed 1.0000; delayed
  all-delay mean 0.8375 vs delayed BC 0.3833. Rows control teacher 30,000 /
  DAgger 176,500; delayed teacher 74,580 / DAgger 368,672; 20 seeds × 12 delays;
  training/eval 751.3 s.
- Replay exact: delayed DAgger delay 20 seed 610150, 367 actions, hash
  `27bd3daebdbd39f2a10e592f594555e7fba0bd5d66a780211b7b1f10d1b80526`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher zero delay | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 / 10.09 |
| H2 independent zero delay fails | task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 control zero delay works | task ≥0.80, collisions ≤0.05, violations ≤0.05 | **pass**, 0.95 / 0.05 / 0.00 |
| H4 delayed BC max robust delay fails | delayed BC task at delay 20 ≤0.20 | **pass**, 0.00 |
| H5 teacher robust through delay 20 | every delay ≤20 teacher task ≥0.80, collisions ≤0.05, violations ≤0.05 | **pass**, 1.00 / 0 / 0 through delay 20 |
| H6 teacher max-delay breaks | delay 30 teacher task ≤0.20 | **pass**, 0.00 |
| H7 delayed DAgger robust through delay 20 | every delay ≤20 delayed DAgger task ≥0.80, collisions ≤0.05, violations ≤0.05 | **pass**, all 1.00 / 0 / 0 |
| H8 held-out delay transfer | every held-out delay `{1,3,5,10,15}` delayed DAgger task ≥0.80, collisions ≤0.05, violations ≤0.05 | **pass**, all 1.00 / 0 / 0 |
| H9 delayed DAgger high-delay floor | mean delayed DAgger success at `{15,20}` ≥0.90 | **pass**, 1.00 |
| H10 delayed DAgger over BC | mean delayed DAgger over delays ≤20 ≥ mean delayed BC +0.40 | **pass**, 1.0000 vs 0.4600 (+0.540) |
| H11 replay/hash | exact | **pass** |
| H12 cost | rows/seeds/delays/seconds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Delay-augmented DAgger closes the 0236 delay-15/20 failures.** Training
  across delays `{0,2,8,12,20}` yields 1.00 task/world success with zero
  collisions/violations at every delay 0–20, including held-out interpolation
  delays `{1,3,5,10,15}`. Control is 0.905 robust mean and degrades at 15/20.
- **Held-out interpolation delays transfer.** Delays 1,3,5,10,15 (excluded from
  training) are all 1.00 / 0 collisions / 0 violations with min sep 9.66–10.00
  and peak formation radius 9.99–10.19.
- **BC is strong near zero but collapses under delay.** Delayed BC reaches
  0.80–0.85 at delays 0–3 but falls to 0.00 at delay 20 with 1.00
  collisions/violations; H4 confirms failure at the max robust delay and H10
  confirms DAgger's +0.540 robust-mean advantage.
- **Extrapolation beyond the robust range remains hard.** Delayed DAgger fails
  at 25 (0.05 task, 0.45 collisions, 0.70 violations) and 30 (0.00, 0.90
  collisions, 1.00 violations), similar to control/teacher breakpoints; do not
  claim arbitrary-delay robustness.
- **Pilot vs formal.** Pilot control robust mean 0.995 and delayed 1.00; formal
  control 0.905 and delayed 1.00. The recovery claim replicated; the control
  degradation was larger on formal seeds.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report positive delay-augmented DAgger recovery and held-out interpolation
   transfer; do not retune 0237 or 0231–0236.
2. Velocity-aware observations/feedforward, noise-history/recurrent filtering,
   or extrapolation delay curricula remain new pre-registrations.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- RFC: [`../../rfcs/0053-drone-actuation-delay.md`](../../rfcs/0053-drone-actuation-delay.md)
- ADR: [`../../decisions/0121-drone-moving-formation-delay-coverage.md`](../../decisions/0121-drone-moving-formation-delay-coverage.md)
- Raw results: `results/drone-moving-formation-delay-coverage/` (ignored)
