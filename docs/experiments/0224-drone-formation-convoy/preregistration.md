# Experiment 0224 — Four-drone formation-convoy corridor task audit

- **Status:** preregistered
- **Date:** 2026-12-17
- **Type:** world #2 / formation-convoy corridor task audit
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy.py`
- **CLI:** `python -m fabline drone-formation-convoy`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0103, ADR 0108,
  experiments 0216–0223

## Question

Can the 2D drone world support a **four-drone formation-convoy corridor task**
where four drones swap to antipodal slots across a horizontal corridor while
maintaining a bounded formation radius, under opt-in canonical collision? Does a
formation-tracking scripted teacher succeed with zero formation/corridor
violations and zero collisions? Does independent PD collide/die, do hover and
random fail, and does a generic separation-aware policy fail because it breaks
the formation/corridor constraints?

## Pilot (disclosed)

Pilot eval seeds `330150–330169`; stability slice `335150–335169`; formal seeds
`340150–340169` were not inspected before this pre-registration.

Geometry: 4 drones; seeded lane center `y ~ U(40,60)`; formation radius
`~ U(7,9)`; base angle in `{0, π/4}`; start center `(24, lane_y)`, target
center `(76, lane_y)`. Each drone's target is the antipodal slot around the
target center, so independent straight paths converge/cross at the midpoint.
Task-layer constraints checked every tick including reset: formation radius
(max distance of any drone to the formation centroid) ≤11.0; every drone stays
within corridor band `lane_y ± 20.0`. Canonical `collision_radius=1.0`; task
success = world success and no formation/corridor violation; no new canonical
state.

Policies: independent PD (`kp=0.2`, `kd=0.5`); generic separation-aware PD
(avoid radius 25, repulsion 4.0, side gain 4.0, settle radius 5.0); formation
teacher (`FormationConvoyPD`: smoothstep slot rotation/translation over
`rotation_steps=420`, `kp=0.2`, `kd=0.5`); hover; per-seed random.

| Policy (330150–330169) | Task succ | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak form rad | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.00 | 0.00 | 1.00 | 0.60 | 0.60 | 0.00 | 0.35 | 17.38 | 115.1 | 0.1269 |
| separation_aware | 0.00 | 0.30 | 0.05 | 1.00 | 1.00 | 1.00 | 0.92 | 23.68 | 1377.4 | 3.3549 |
| formation_teacher | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.41 | 8.94 | 468.9 | 10.3710 |
| hover | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.07 | 8.94 | 1500.0 | 0.0000 |
| random | 0.00 | 0.00 | 0.25 | 1.00 | 1.00 | 0.85 | 0.94 | 44.12 | 1500.0 | -0.0375 |

Pilot replay formation teacher seed 330150: 468 actions, exact. 13.0 s.

Stability slice `335150–335169` repeated the pattern: formation teacher 1.00
task/world success / 0 collisions / 0 violations / min sep 9.28 / peak
formation radius 8.85 / 468.8 steps; independent 0.00 / collisions 1.00;
separation_aware 0.00 task (world 0.35, collisions 0.25, violations 1.00,
peak formation radius 22.33); hover/random 0.00; all gates pass; replay seed
335150, 471 actions, exact.

## Method

- Task `world.drone.formation-convoy.v1`: four drones at a seeded diamond/cross
  formation around `(24, lane_y)` with radius `U(7,9)`, targets antipodal
  around `(76, lane_y)`, same lane center; 1,500 max steps; target radius 1.0;
  canonical `drone_collision_radius=1.0`.
- Task-layer formation/corridor constraints:
  - formation radius `max_i ||p_i - centroid(p)|| <= 11.0` at every tick
    including reset;
  - every drone within `|y - lane_y| <= 20.0` at every tick.
  Task success requires world success (all alive and at targets) and no
  formation/corridor violation; report separate violation rates, min pairwise
  separation, peak formation radius, steps, score, final distance.
- Policies: independent PD, generic separation-aware PD, formation-tracking
  teacher, hover, per-seed random.
- Formal evaluation: fresh seeds `340150–340169`; replay formation teacher seed
  340150; no learned baseline in this task audit; no benchmark freeze.
- Frozen `drone-v0.1` untouched; world defaults and canonical collision
  behavior unchanged.

## Gates

| Gate | Threshold |
|---|---|
| H1 collision active | independent collisions ≥0.80, task success ≤0.20 |
| H2 formation teacher success | task ≥0.80, world ≥0.80, collisions ≤0.05 |
| H3 formation constraint | teacher formation violations ≤0.05, corridor violations ≤0.05 |
| H4 formation gap | teacher task success ≥ independent +0.60 |
| H5 hover/random fail | both task success ≤0.20 |
| H6 teacher separation margin | min min separation ≥4 × collision radius (4.0) |
| H7 replay/hash | exact |
| H8 cost | seeds/steps/radius/policies reported |
| H9 avoidance fails task | separation_aware task success ≤0.20 and violation rate ≥0.80 |

## Freeze rule

- All gates pass: formation-convoy corridor task audit valid; no benchmark
  freeze.
- H1 fail: collision does not trigger; fix/test core before task.
- H2/H3/H6 fail: formation teacher or formation constraint invalid; report
  honestly, do not tune on formal seeds.
- H4/H5/H9 fail: task does not discriminate formation teacher from
  independent/hover/random/generic avoidance; report honestly.
- H7/H8 fail: determinism/reporting issue; fix before interpreting.
- Do not tune geometry, radius ranges, limits, gains, rotation steps, formal
  seeds, or world defaults on test; do not freeze a benchmark.

## Do not

- Add learned baselines or benchmark freeze here.
- Change default world behavior, canonical collision, or frozen `drone-v0.1`.
- Mix drone and factory scores.
