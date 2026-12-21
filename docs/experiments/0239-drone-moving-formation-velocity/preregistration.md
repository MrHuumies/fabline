# Experiment 0239 — Velocity-aware local observation for moving-formation extrapolation

- **Status:** preregistered
- **Date:** 2026-12-21
- **Type:** world #2 / velocity-aware local observation feature ablation + velocity extrapolation
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_velocity.py`
- **CLI:** `python -m fabline drone-moving-formation-velocity`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0118,
  ADR 0115–0122, experiments 0225, 0231–0238

## Question

Does adding two canonical mean-target-velocity channels to the shared local
observation (19-feature velocity-aware view vs 17-feature local view) improve
extrapolation to unseen target velocities under the 0234 geometry/velocity
coverage training budget while preserving default behavior and extrapolation
safety/constraints?

## Pilot (disclosed)

Pilot eval seeds `640150–640169`; formal seeds `650150–650169` were not
inspected before this pre-registration. Both conditions train on the 11 0233
training variants (`default`, low/high lane, wide/far travel, small/large
formation, slow/fast/reverse/vertical target) with 66 teacher + 2 × 66 DAgger
episodes cycling variants (6/variant/round), seeds 31000/32000/33000, shared
64×64 MLP max_iter 300, sensor range 60. Local condition uses the existing
17-feature local view; velocity condition appends `[mean target_vx /
thrust_max, mean target_vy / thrust_max]` = 19 features (canonical
`DroneState.target_velocities`; no canonical state change). Pilot 718.0 s.

Evaluation: default plus four extrapolation variants beyond the training
velocity set: `heldout_very_slow` (0.15,0), `heldout_fast` (1.5,0),
`heldout_vertical_high` (0,0.4), `heldout_reverse_fast` (-1.2,0); all teacher
1.00 task/world / 0 collisions/violations in pilot.

| Variant | Velocity | Split | Teacher | Local BC | Local DAgger | Velocity BC | Velocity DAgger | Coll | Viol | Min sep | Peak rad |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | train | 1.00 | 0.00 | **1.00** | 0.00 | **1.00** | 0.00 | 0.00 | 10.25 | 10.31 |
| heldout_very_slow | (0.15,0) | extrap | 1.00 | 0.00 | **1.00** | 0.00 | **1.00** | 0.00 | 0.00 | 10.05 | 10.41 |
| heldout_fast | (1.5,0) | extrap | 1.00 | 0.00 | 0.65 | 0.00 | 0.75 | 0.25 | 0.15 | 0.87 | 32.10 |
| heldout_vertical_high | (0,0.4) | extrap | 1.00 | 0.00 | 1.00 | 0.00 | 0.65 | 0.00 | 0.35 | 9.00 | 15.80 |
| heldout_reverse_fast | (-1.2,0) | extrap | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.50 | 0.91 | 21.48 |

Pilot summary: local BC mean 0.00, velocity BC mean 0.00; local extrapolation
mean 0.6625, velocity extrapolation mean 0.6000. Rows local teacher 98,844 /
final DAgger 442,260; velocity teacher 98,844 / final DAgger 575,168. Local
DAgger: default 1.00, very_slow 1.00, fast 0.65 (0.35 formation violations,
peak 13.86), vertical_high 1.00, reverse_fast 0.00 (collisions 1.00, violations
0.40, peak 15.26). Velocity DAgger: default 1.00, very_slow 1.00, fast 0.75
(collisions 0.25, formation violations 0.15, peak 32.10), vertical_high 0.65
(formation/corridor violations 0.35, peak 15.80), reverse_fast 0.00 (collisions
1.00, violations 0.50, peak 21.48). Teacher 1.00 / 0 / 0 / min sep 10.28 / peak
10.02 all variants; independent PD 0.00 / collisions 1.00 all. Pilot replay
velocity DAgger default seed 640150: 373 actions, exact hash
`aecfeb777c61089a21cd79289a8382923d73998d5c439315fbaa09841050d7c2`.
Pilot gates H1–H6, H9, H10 pass; H7 velocity extrapolation and H8
velocity-over-local extrapolation fail. Formal design/gates are unchanged and
formal seeds are fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232 (target
  velocity default `(0.6,0)` for training variants from 0233; formation radius
  ≤11.0, corridor band ±20, canonical collision radius 1.0).
- 17-feature local condition: existing `local_observation`; 19-feature
  velocity-aware condition appends mean target-vx/vy normalized by `thrust_max`
  (2.0); binary and other features unchanged; no canonical state/hash change.
- Both conditions: 66 teacher + 2 × 66 DAgger episodes cycling the 11 0233
  training variants (6/variant/round), seeds 31000/32000/33000; shared 64×64
  MLP (StandardScaler, max_iter 300, random_state 0), sensor range 60.
- Evaluate independent PD, teacher, local BC, local DAgger, velocity BC,
  velocity DAgger on default + four velocity extrapolation variants over fresh
  seeds 650150–650169; replay velocity DAgger default seed 650150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails all | every variant task success ≤0.20, collisions ≥0.80 |
| H3 local default works | default local DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H4 velocity default works | default velocity DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H5 local BC weak | mean local BC success across five eval variants ≤0.20 |
| H6 velocity BC weak | mean velocity BC success across five eval variants ≤0.20 |
| H7 velocity extrapolation | every extrapolation variant velocity DAgger task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H8 velocity over local extrap | mean velocity DAgger success over four extrapolation variants ≥ mean local DAgger +0.20 |
| H9 replay/hash | exact (velocity DAgger default seed 650150) |
| H10 cost | rows/seeds/variants/seconds reported |

## Freeze rule

- All gates pass: velocity-aware observation improves unseen-velocity
  extrapolation and is safe; no benchmark freeze.
- H7/H8 fail: velocity-aware feature claim differs; report mixed/negative
  honestly without test tuning.
- H1/H2/H3/H4 fail: task/baseline invalid; report.
- H5/H6 fail: BC unexpectedly strong; report.
- H9/H10 fail: determinism/reporting issue; fix before interpreting.
- Do not tune observations, features, training budgets, variants, gates, or
  formal seeds on test; do not retune 0231–0238.

## Do not

- Change canonical state/physics/collision or frozen `drone-v0.1`.
- Add hidden state or new mechanics/features beyond the documented two
  canonical target-velocity channels.
- Freeze a benchmark or mix drone/factory scores.
