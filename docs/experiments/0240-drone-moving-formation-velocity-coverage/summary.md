# Experiment 0240 — Extrapolation-velocity coverage DAgger for moving formation

- **Status:** complete (**positive**: all 12 gates pass; coverage DAgger 1.00
  task/world success / 0 collisions / 0 violations on all 9 evaluated variants,
  including all four extrapolation-train and all four held-out velocities;
  coverage extrapolation mean 1.00 vs control 0.6625; coverage BC mean 0.0333;
  no retuning; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-22
- **Type:** world #2 / extrapolation-velocity coverage curriculum + held-out velocity transfer
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_velocity_coverage.py`
- **CLI:** `python -m fabline drone-moving-formation-velocity-coverage`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0118,
  ADR 0115–0123, experiments 0225, 0231–0239

## Result in one paragraph

**Expanding the geometry/target-velocity coverage set with the four 0239
extrapolation velocities recovers far-velocity control and transfers to fresh
held-out velocities safely; all 12 gates pass.** On fresh seeds
670150–670169, coverage DAgger (15 training variants: the 11 0233 variants plus
`(0.15,0)`, `(1.5,0)`, `(0,0.4)`, `(-1.2,0)`) reaches **1.00 task/world
success / 0 collisions / 0 formation+corridor violations on all 9 evaluated
variants**: default, the four `extrap_train` velocities, and four `heldout`
velocities (`(0.2,0)`, `(1.6,0)`, `(0,0.45)`, `(-1.4,0)`); min sep 6.94–9.94,
peak formation radius 9.98–10.57, score 10.2611–10.2623. Control (11 base
variants only) reaches 1.00 on default, `(0.15,0)`, and `(0,0.4)`, but fails
far extrapolation: `(1.5,0)` 0.65 (0.25 formation violations, peak 13.05),
`(-1.2,0)` 0.00 (1.00 collisions, 0.45 formation violations, peak 15.27);
control extrapolation mean 0.6625 vs coverage 1.00 (+0.3375). On held-out
velocities control is 0.95 on `(0.2,0)`, 0.55 on `(1.6,0)` (0.30 collisions,
0.45 formation / 0.30 corridor violations, peak 36.99), 0.85 on `(0,0.45)`
(0.15 corridor violations), and 0.00 on `(-1.4,0)` (1.00 collisions, 0.45
formation violations, peak 23.52); coverage is 1.00 on all four. Coverage BC
averages 0.0333; teacher is 1.00 / 0 / 0 on all nine variants (min sep 10.04,
peak 9.97); independent PD is 0.00 / collisions 1.00 all. Replay exact
(coverage DAgger default seed 670150, 379 actions, hash
`197b638aca15d04b55e2753d3cca076cf9b7324c0827dfbdd7f70f1435460ff8`); no
retuning; frozen `drone-v0.1` untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `660150–660169`; formal seeds `670150–670169` were not
inspected before pre-registration. Two conditions share the 17-feature local
view, 64×64 MLP max_iter 300, sensor range 60, 2 DAgger rounds, and training
seeds 31000/32000/33000:

- Control: 11 0233 training variants; 66 teacher + 2 × 66 DAgger episodes
  (6/variant/round).
- Coverage: 11 base + four extrapolation velocities = 15 variants; 75 teacher +
  2 × 75 DAgger episodes (5/variant/round).

Pilot 741.2 s:

| Variant | Velocity | Split | Teacher | Control | Coverage BC | Coverage DAgger | Coll | Viol | Min sep | Peak rad |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | base | 1.00 | 1.00 | 0.10 | **1.00** | 0.00 | 0.00 | 9.81 | 10.21 |
| extrap_very_slow | (0.15,0) | extrap_train | 1.00 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.78 | 10.29 |
| extrap_fast | (1.5,0) | extrap_train | 1.00 | 0.40 | 0.00 | **1.00** | 0.00 | 0.00 | 9.85 | 9.99 |
| extrap_vertical_high | (0,0.4) | extrap_train | 1.00 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 7.75 | 10.25 |
| extrap_reverse_fast | (-1.2,0) | extrap_train | 1.00 | 0.05 | 0.05 | **1.00** | 0.00 | 0.00 | 9.83 | 10.23 |
| heldout_slow_mid | (0.2,0) | heldout | 1.00 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.78 | 10.27 |
| heldout_fast_extrap | (1.6,0) | heldout | 1.00 | 0.40 | 0.00 | **1.00** | 0.00 | 0.00 | 9.86 | 9.95 |
| heldout_vertical_extrap | (0,0.45) | heldout | 1.00 | 0.80 | 0.00 | **1.00** | 0.00 | 0.00 | 7.00 | 10.30 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 1.00 | 0.00 | 0.05 | **1.00** | 0.00 | 0.00 | 9.83 | 10.14 |

Pilot summary: control extrapolation mean 0.6125; coverage extrapolation mean
1.0000; coverage all mean 1.0000 vs coverage BC 0.0222. Rows control teacher
98,844 / final DAgger 442,260; coverage teacher 112,264 / final DAgger 481,328.
Pilot replay coverage DAgger default seed 660150: 380 actions, hash
`dc14a9d25d1209126bc222ad40671c2e7a1fcf3cd83fe692f480579979e50d1d`. All 12
pilot gates pass. Formal design/gates unchanged and formal seeds fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232 (formation
  radius ≤11.0, corridor band ±20, canonical collision radius 1.0, default
  target velocity `(0.6,0)`).
- Shared 17-feature `local_observation`; no canonical state/physics/feature
  change.
- Control: 66 teacher + 2 × 66 DAgger episodes cycling 11 0233 variants
  (6/variant/round), seeds 31000/32000/33000.
- Coverage: 75 teacher + 2 × 75 DAgger episodes cycling 15 variants (11 base +
  four extrapolation velocities; 5/variant/round), seeds 31000/32000/33000.
- Both: shared 64×64 MLP (`StandardScaler`, max_iter 300, random_state 0),
  sensor range 60.
- Evaluate independent PD, teacher, control DAgger, coverage BC, coverage
  DAgger on default + four `extrap_train` + four `heldout` velocities over
  fresh seeds 670150–670169; replay coverage DAgger default seed 670150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 670150–670169)

Rows: control teacher 98,844 / final DAgger 442,260; coverage teacher 112,264 /
final DAgger 481,328; 20 seeds × 9 variants; 649.4 s. Replay exact: coverage
DAgger default seed 670150, 379 actions, hash
`197b638aca15d04b55e2753d3cca076cf9b7324c0827dfbdd7f70f1435460ff8`.

| Variant | Velocity | Split | Teacher | Control | Coverage BC | Coverage DAgger | Coll | Viol | Min sep | Peak rad | Steps | Score |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | base | 1.00 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.94 | 10.16 | 377.8 | 10.2620 |
| extrap_very_slow | (0.15,0) | extrap_train | 1.00 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.92 | 10.08 | 378.9 | 10.2621 |
| extrap_fast | (1.5,0) | extrap_train | 1.00 | 0.65 | 0.00 | **1.00** | 0.00 | 0.00 | 9.93 | 10.01 | 379.1 | 10.2621 |
| extrap_vertical_high | (0,0.4) | extrap_train | 1.00 | 1.00 | 0.05 | **1.00** | 0.00 | 0.00 | 7.69 | 10.52 | 453.1 | 10.2623 |
| extrap_reverse_fast | (-1.2,0) | extrap_train | 1.00 | 0.00 | 0.10 | **1.00** | 0.00 | 0.00 | 9.85 | 10.28 | 374.4 | 10.2611 |
| heldout_slow_mid | (0.2,0) | heldout | 1.00 | 0.95 | 0.00 | **1.00** | 0.00 | 0.00 | 9.92 | 10.10 | 378.6 | 10.2620 |
| heldout_fast_extrap | (1.6,0) | heldout | 1.00 | 0.55 | 0.00 | **1.00** | 0.00 | 0.00 | 9.93 | 9.98 | 379.2 | 10.2621 |
| heldout_vertical_extrap | (0,0.45) | heldout | 1.00 | 0.85 | 0.00 | **1.00** | 0.00 | 0.00 | 6.94 | 10.57 | 473.1 | 10.2623 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 1.00 | 0.00 | 0.15 | **1.00** | 0.00 | 0.00 | 9.81 | 10.31 | 392.6 | 10.2611 |

- Teacher: 1.00 task/world success / 0 collisions / 0 formation/corridor
  violations / min sep 10.038 / peak 9.973 on all nine variants.
- Independent PD: 0.00 task/world / collisions 1.00 on all nine variants.
- Coverage BC mean 0.0333 across nine variants (0.05 `extrap_vertical_high`,
  0.10 `extrap_reverse_fast`, 0.15 `heldout_reverse_extrap`; 0.00 elsewhere),
  with collisions 0.85–1.00 and violations 0.85–0.95 on the three nonzero
  variants.
- Coverage DAgger: 1.00 task/world / 0 collisions / 0 formation/corridor
  violations on all nine variants; min sep 6.935–9.937; peak formation radius
  9.98–10.57; mean steps 374.4–473.1; score 10.2611–10.2623.
- Control failures: `extrap_fast` 0.65 (0.25 formation violations, min sep
  1.05, peak 13.05, 773.4 steps, score 6.747); `extrap_reverse_fast` 0.00
  (1.00 collisions, 0.45 formation violations, min sep 0.91, peak 15.27,
  1263.3 steps, score 0.206); `heldout_slow_mid` 0.95; `heldout_fast_extrap`
  0.55 (0.30 collisions, 0.45 formation / 0.30 corridor violations, min sep
  0.92, peak 36.99, 885.0 steps, score 5.651); `heldout_vertical_extrap` 0.85
  (0.15 corridor violations); `heldout_reverse_extrap` 0.00 (1.00 collisions,
  0.45 formation violations, min sep 0.90, peak 23.52, 1181.5 steps, score
  0.172).
- Summary: control extrapolation mean 0.6625, coverage extrapolation mean
  1.0000 (+0.3375); coverage all mean 1.0000 vs coverage BC 0.0333 (+0.9667).

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 0 / 0 / 0 / 10.04 |
| H2 independent fails all | every variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 control default works | default control DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 |
| H4 coverage default works | default coverage DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 |
| H5 extrapolation recovered | every extrap_train variant coverage DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, all four 1.00 / 0.00 / 0.00 |
| H6 held-out velocity transfer | every heldout variant coverage DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, all four 1.00 / 0.00 / 0.00 |
| H7 collision safety | every variant coverage DAgger collisions ≤0.05, min sep ≥4 × collision radius | pass, 0.00 / min 6.94 |
| H8 constraints preserved | every variant coverage DAgger formation/corridor violations ≤0.05 | pass, 0.00 / 0.00 |
| H9 coverage improves extrap | mean coverage DAgger success over four extrap_train variants ≥ mean control +0.30 | pass, 1.0000 vs 0.6625 (+0.3375) |
| H10 coverage over BC | mean coverage DAgger success over nine eval variants ≥ mean coverage BC +0.40 | pass, 1.0000 vs 0.0333 (+0.9667) |
| H11 replay/hash | exact (coverage DAgger default seed 670150) | pass |
| H12 cost | rows/seeds/variants/seconds reported | pass |

`positive = true`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Extrapolation-velocity coverage works.** Adding the four 0239 extrapolation
  velocities to the 11-variant coverage set and training 75 teacher + 2 × 75
  DAgger episodes recovers the fast/reverse failures and transfers to all four
  fresh held-out velocities at 1.00 with zero collisions and constraints.
- **Control confirms the gap.** The 11-variant control still fails far fast
  (0.65, 0.25 formation violations) and reverse-fast (0.00, 1.00 collisions,
  0.45 formation violations), and degrades on held-out fast (0.55, 0.30
  collisions, 0.45 formation violations) and reverse (0.00, 1.00 collisions);
  extrapolation mean 0.6625 vs coverage 1.00.
- **BC remains insufficient.** Coverage BC averages 0.0333 and only scores
  0.05–0.15 on three variants, with collisions 0.85–1.00 and violations
  0.85–0.95; DAgger is required at this budget.
- **Pilot vs formal.** Pilot control extrap mean 0.6125 vs coverage 1.0000;
  formal control 0.6625 vs coverage 1.0000. Pilot coverage BC 0.0222 vs formal
  0.0333; conclusion unchanged and formal seeds fresh.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report positive extrapolation-velocity coverage result; do not retune 0231–
   0240.
2. Noise-history/recurrent filtering, broader wind/noise curricula, offline
   flight-log control, or new task/world-model mechanics remain new
   pre-registrations.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- RFCs: [`../../rfcs/0048-drone-moving-targets.md`](../../rfcs/0048-drone-moving-targets.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- ADR: [`../../decisions/0124-drone-moving-formation-velocity-coverage.md`](../../decisions/0124-drone-moving-formation-velocity-coverage.md)
- Raw results: `results/drone-moving-formation-velocity-coverage/` (ignored)
