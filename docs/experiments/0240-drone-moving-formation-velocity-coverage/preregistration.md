# Experiment 0240 — Extrapolation-velocity coverage DAgger for moving formation

- **Status:** preregistered
- **Date:** 2026-12-22
- **Type:** world #2 / extrapolation-velocity coverage curriculum + held-out velocity transfer
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_velocity_coverage.py`
- **CLI:** `python -m fabline drone-moving-formation-velocity-coverage`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0118,
  ADR 0115–0123, experiments 0225, 0231–0239

## Question

Does expanding the 0234 geometry/target-velocity coverage training set with the
four 0239 extrapolation velocities (`(0.15,0)`, `(1.5,0)`, `(0,0.4)`,
`(-1.2,0)`) recover far-velocity extrapolation and transfer to new held-out
velocities beyond both training sets, while preserving default behavior and
safety/constraints under the shared 17-feature local-view DAgger budget?

## Pilot (disclosed)

Pilot validation seeds `660150–660169`; formal seeds `670150–670169` were not
inspected before this pre-registration. Two conditions share the 17-feature
local view, 64×64 MLP (max_iter 300, sensor range 60), 2 DAgger rounds and
training seeds 31000/32000/33000:

- **Control:** 0234/0239 training set, the 11 0233 variants (`default`,
  low/high lane, wide/far travel, small/large formation, slow/fast/reverse/
  vertical target); 66 teacher + 2 × 66 DAgger episodes (6/variant/round).
- **Coverage:** control set plus four extrapolation velocities
  (`extrap_very_slow` `(0.15,0)`, `extrap_fast` `(1.5,0)`,
  `extrap_vertical_high` `(0,0.4)`, `extrap_reverse_fast` `(-1.2,0)`);
  15 variants total; 75 teacher + 2 × 75 DAgger episodes
  (5/variant/round).

Evaluation: default, the four `extrap_train` velocities, and four fresh
`heldout` velocities beyond both sets: `heldout_slow_mid` `(0.2,0)`,
`heldout_fast_extrap` `(1.6,0)`, `heldout_vertical_extrap` `(0,0.45)`,
`heldout_reverse_extrap` `(-1.4,0)`. Pilot 741.2 s.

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
Coverage DAgger default seed 660150: 380 actions, exact hash
`dc14a9d25d1209126bc222ad40671c2e7a1fcf3cd83fe692f480579979e50d1d`.
Pilot all 12 gates pass. Formal design/gates are unchanged and formal seeds are
fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232 (formation
  radius ≤11.0, corridor band ±20, canonical collision radius 1.0, default
  target velocity `(0.6,0)`).
- Shared 17-feature `local_observation`; no canonical state/physics/feature
  change.
- Control: 66 teacher + 2 × 66 DAgger episodes cycling the 11 0233 training
  variants (6/variant/round), seeds 31000/32000/33000.
- Coverage: 75 teacher + 2 × 75 DAgger episodes cycling the 15 variants
  (11 base + 4 extrapolation velocities; 5/variant/round), seeds
  31000/32000/33000.
- Both: shared 64×64 MLP (`StandardScaler`, max_iter 300, random_state 0),
  sensor range 60.
- Evaluate independent PD, teacher, control DAgger, coverage BC, coverage
  DAgger on default + four extrapolation-train + four held-out velocities over
  fresh seeds 670150–670169; replay coverage DAgger default seed 670150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails all | every variant task success ≤0.20, collisions ≥0.80 |
| H3 control default works | default control DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H4 coverage default works | default coverage DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H5 extrapolation recovered | every extrap_train variant coverage DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H6 held-out velocity transfer | every heldout variant coverage DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H7 collision safety | every variant coverage DAgger collisions ≤0.05, min sep ≥4 × collision radius |
| H8 constraints preserved | every variant coverage DAgger formation/corridor violations ≤0.05 |
| H9 coverage improves extrap | mean coverage DAgger success over four extrap_train variants ≥ mean control DAgger +0.30 |
| H10 coverage over BC | mean coverage DAgger success over all nine eval variants ≥ mean coverage BC +0.40 |
| H11 replay/hash | exact (coverage DAgger default seed 670150) |
| H12 cost | rows/seeds/variants/seconds reported |

## Freeze rule

- All gates pass: extrapolation-velocity coverage recovers far extrapolation
  and transfers to held-out velocities safely; report positive; no benchmark
  freeze.
- Any gate fails: report mixed/negative honestly without test tuning.
- H1/H2/H3/H4 fail: task/baseline invalid; report.
- H11/H12 fail: determinism/reporting issue; fix before interpreting.
- Do not tune observations, features, training budgets, variants, gates, or
  formal seeds on test; do not retune 0231–0239.

## Do not

- Change canonical state/physics/collision or frozen `drone-v0.1`.
- Add hidden state, new features, or new mechanics.
- Freeze a benchmark or mix drone/factory scores.
