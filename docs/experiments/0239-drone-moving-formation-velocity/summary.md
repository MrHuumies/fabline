# Experiment 0239 — Velocity-aware local observation for moving-formation extrapolation

- **Status:** complete (**negative feature-gain result / mixed extrapolation**:
  8 of 10 gates pass; velocity-aware 19-feature DAgger and 17-feature local
  DAgger both average 0.6125 on unseen velocity extrapolation; H7 velocity
  extrapolation and H8 velocity-over-local fail; no retuning; no benchmark
  freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-21
- **Type:** world #2 / velocity-aware local observation feature ablation + velocity extrapolation
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_velocity.py`
- **CLI:** `python -m fabline drone-moving-formation-velocity`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0118,
  ADR 0115–0123, experiments 0225, 0231–0238

## Result in one paragraph

**Adding canonical target-velocity channels does not improve unseen-velocity
extrapolation at the coverage training budget; both policies fail H7/H8.**
On fresh seeds 650150–650169, both 17-feature local DAgger and 19-feature
velocity-aware DAgger (`local_observation` + mean target-vx/vy / `thrust_max`)
reach 1.00 task/world success / 0 collisions / 0 violations on default and
`heldout_very_slow` `(0.15,0)`, but extrapolation diverges: on `heldout_fast`
`(1.5,0)` local is 0.35 (collisions 0.10, formation violations 0.65, peak
36.21) vs velocity 0.60 (collisions 0.40, formation violations 0.35, peak
32.14); on `heldout_vertical_high` `(0,0.4)` local is 1.00 vs velocity 0.85
(formation/corridor violations 0.15, peak 15.56); on `heldout_reverse_fast`
`(-1.2,0)` local is 0.10 (collisions 0.90, violations 0.55) vs velocity 0.00
(collisions 1.00, violations 0.65). Extrapolation mean is **0.6125 for both**
(H8 requires velocity ≥ local +0.20). Both BC policies are 0.00 on every
variant. Teacher is 1.00 task/world / 0 collisions / 0 violations on all five
variants; independent PD is 0.00 / collisions 1.00 all. H1–H6, H9, H10 pass;
H7, H8 fail; `positive = false`; no retuning; replay exact; frozen
`drone-v0.1` untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `640150–640169`; formal seeds `650150–650169` were not
inspected before pre-registration. Both conditions train on the 11 0233
training variants (default, low/high lane, wide/far travel, small/large
formation, slow/fast/reverse/vertical target) with 66 teacher + 2 × 66 DAgger
episodes cycling variants (6/variant/round), seeds 31000/32000/33000, shared
64×64 MLP max_iter 300, sensor range 60. Local condition uses the existing
17-feature local view; velocity condition appends `[mean target_vx / thrust_max,
mean target_vy / thrust_max]` = 19 features (canonical
`DroneState.target_velocities`; no canonical state change). Pilot 718.0 s.

| Variant | Velocity | Split | Teacher | Local BC | Local DAgger | Velocity BC | Velocity DAgger | Coll | Viol | Min sep | Peak rad |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | train | 1.00 | 0.00 | **1.00** | 0.00 | **1.00** | 0.00 | 0.00 | 10.25 | 10.31 |
| heldout_very_slow | (0.15,0) | extrap | 1.00 | 0.00 | **1.00** | 0.00 | **1.00** | 0.00 | 0.00 | 10.05 | 10.41 |
| heldout_fast | (1.5,0) | extrap | 1.00 | 0.00 | 0.65 | 0.00 | 0.75 | 0.25 | 0.15 | 0.87 | 32.10 |
| heldout_vertical_high | (0,0.4) | extrap | 1.00 | 0.00 | 1.00 | 0.00 | 0.65 | 0.00 | 0.35 | 9.00 | 15.80 |
| heldout_reverse_fast | (-1.2,0) | extrap | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.50 | 0.91 | 21.48 |

Pilot summary: local BC mean 0.00, velocity BC mean 0.00; local extrapolation
mean 0.6625, velocity extrapolation mean 0.6000. Rows local teacher 98,844 /
final DAgger 442,260; velocity teacher 98,844 / final DAgger 575,168. Pilot
replay velocity DAgger default seed 640150: 373 actions, exact hash
`aecfeb777c61089a21cd79289a8382923d73998d5c439315fbaa09841050d7c2`.
Pilot gates H1–H6, H9, H10 pass; H7 and H8 fail. Formal design/gates are
unchanged and formal seeds are fresh.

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

## Formal results (fresh seeds 650150–650169)

Rows: local teacher 98,844 / final DAgger 442,260; velocity teacher 98,844 /
final DAgger 575,168; 20 seeds × 5 variants; training/eval 732.8 s. Replay
exact: velocity DAgger default seed 650150, 372 actions, hash
`417903b4494970ef6c5631d57be3bc681fc4267827bf34a82b4b7f5e998ad017`.

- Teacher: 1.00 task/world success / 0 collisions / 0 formation/corridor
  violations / min sep 9.971 / peak 9.889 on all five variants.
- Independent PD: 0.00 task/world / collisions 1.00 on all five.
- Local BC and velocity BC: 0.00 task success on all five variants.
- Default: local DAgger 1.00 / velocity 1.00, both 0 collisions/violations
  (min sep 9.87/9.88, peak 10.13/10.12, steps 415.1/438.2, score
  10.261/10.262).
- `heldout_very_slow` `(0.15,0)`: local 1.00 / velocity 1.00, both 0/0
  (min sep 9.88/9.83, peak 10.23/10.38, steps 449.2/477.6).
- `heldout_fast` `(1.5,0)`: local 0.35 (collisions 0.10, violations 0.65
  formation / 0.10 corridor, peak 36.21, steps 1108.4, score 3.709) vs velocity
  0.60 (collisions 0.40, formation violations 0.35, peak 32.14, steps 803.7,
  score 6.169).
- `heldout_vertical_high` `(0,0.4)`: local 1.00 (0/0, min sep 9.90, peak
  10.21, steps 496.1) vs velocity 0.85 (0 collisions, formation/corridor
  violations 0.15, min sep 8.72, peak 15.56, steps 624.5, score 8.757).
- `heldout_reverse_fast` `(-1.2,0)`: local 0.10 (collisions 0.90, formation
  violations 0.55, peak 15.25, steps 1263.0, score 1.203) vs velocity 0.00
  (collisions 1.00, formation violations 0.65, peak 21.59, steps 1362.3, score
  0.186).
- Summary: local extrapolation mean 0.6125, velocity extrapolation mean
  0.6125 (H8 requires velocity ≥ local +0.20).

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 0 / 0 / 0 / 9.97 |
| H2 independent fails all | every variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 local default works | default local DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 |
| H4 velocity default works | default velocity DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 |
| H5 local BC weak | mean local BC success ≤0.20 | pass, 0.00 |
| H6 velocity BC weak | mean velocity BC success ≤0.20 | pass, 0.00 |
| H7 velocity extrapolation | every extrap variant velocity DAgger task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | fail, fast 0.60/0.40 collisions, vertical_high 0.85/0.15 violations, reverse_fast 0.00/1.00 collisions |
| H8 velocity over local extrap | mean velocity DAgger extrap ≥ mean local +0.20 | fail, 0.6125 vs 0.6125 |
| H9 replay/hash | exact | pass |
| H10 cost | rows/seeds/variants/seconds reported | pass |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Velocity-aware features do not improve extrapolation.** Both views average
  0.6125 across the four unseen velocity variants; velocity is better on fast
  x-targets (0.60 vs 0.35) but worse on vertical-high (0.85 vs 1.00) and
  reverse-fast (0.00 vs 0.10). H7 and H8 fail.
- **Both policies handle very slow targets and default.** Very slow `(0.15,0)`
  and default `(0.6,0)` are 1.00 with zero collisions/violations under both
  views; BC fails every variant.
- **Extrapolation still fails safety and constraints.** Fast target yields
  collisions/formation violations (local 0.10 collisions / 0.65 formation
  violations; velocity 0.40 collisions / 0.35 formation violations);
  vertical-high velocity has 0.15 formation+corridor violations; reverse-fast
  collides 0.90–1.00 and has 0.55–0.65 formation violations.
- **Pilot vs formal.** Pilot local extrap mean 0.6625 vs velocity 0.6000;
  formal ties at 0.6125. The negative feature-gain conclusion is unchanged;
  formal is slightly harder for local and slightly better for velocity on fast
  targets.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report negative velocity-aware feature result and H7/H8 failures; do not
   retune 0239 or 0231–0238.
2. Extrapolation velocity curricula, noise-history/recurrent filtering, or new
   task mechanics remain new pre-registrations.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- RFCs: [`../../rfcs/0048-drone-moving-targets.md`](../../rfcs/0048-drone-moving-targets.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- ADR: [`../../decisions/0123-drone-moving-formation-velocity.md`](../../decisions/0123-drone-moving-formation-velocity.md)
- Raw results: `results/drone-moving-formation-velocity/` (ignored)
