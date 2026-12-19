# Experiment 0231 — Four-drone moving-formation convoy task audit

- **Status:** preregistered
- **Date:** 2026-12-19
- **Type:** world #2 / moving-formation convoy task audit
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation.py`
- **CLI:** `python -m fabline drone-moving-formation`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0115,
  experiments 0190–0201, 0224, 0230

## Question

Can the 2D drone world support a four-drone **moving-formation convoy task**
where targets translate along a corridor while four drones swap to antipodal
slots around the moving target formation, maintaining bounded formation radius
and corridor constraints under opt-in canonical collision? Does a moving-slot
formation teacher succeed with zero violations/collisions while independent PD,
generic separation-aware avoidance, hover, and random fail?

## Pilot (disclosed)

Pilot eval seeds `480150–480169`; formal seeds `490150–490169` were not
inspected before this pre-registration. Geometry: 4 drones; lane center
`y ~ U(40,60)`; formation radius `~ U(7,9)`; base angle `{0, π/4}`; start center
`(24, lane_y)`, target center initially `(60, lane_y)` with constant target
velocity `(0.6, 0)` world units/s (existing RFC 0048 moving targets); targets
are antipodal slots around the moving target center. Task-layer constraints
checked every tick including reset: formation radius ≤11.0; every drone within
corridor band `lane_y ± 20.0`. Canonical collision radius 1.0; task success =
world success and no formation/corridor violation; no new canonical state.

Policies: independent PD (`kp=0.2`, `kd=0.5`); generic separation-aware PD
(avoid radius 25, repulsion 4, side gain 4, settle radius 5); moving-slot
formation teacher (`MovingFormationTeacher`: smoothstep rotation/translation
toward the moving target center with target-velocity feedforward,
`rotation_steps=420`); hover; per-seed random.

| Policy (480150–480169) | Task succ | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak form rad | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.00 | 0.00 | 1.00 | 0.35 | 0.35 | 0.00 | 0.33 | 11.26 | 109.0 | 0.0897 |
| separation_aware | 0.00 | 0.00 | 0.40 | 1.00 | 1.00 | 1.00 | 0.01 | 24.77 | 1487.2 | 0.2270 |
| moving_teacher | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.00 | 10.03 | 375.0 | 10.2616 |
| hover | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.00 | 8.98 | 1500.0 | -0.2322 |
| random | 0.00 | 0.00 | 0.25 | 1.00 | 1.00 | 0.90 | 0.94 | 52.27 | 1500.0 | -0.2288 |

Pilot replay moving teacher seed 480150: 374 actions, exact; 14.2 s. All nine
pilot gates pass. Formal design/gates are unchanged and formal seeds are fresh.

## Method

- Task `world.drone.moving-formation.v1`: four drones start at seeded
  diamond/cross formation around `(24, lane_y)`, targets are antipodal slots
  around moving target center initially `(60, lane_y)` with constant velocity
  `(0.6, 0)`; max 1,500 steps; target radius 1.0; canonical collision radius
  1.0; `DroneState.target_velocities` carries the moving-target contract.
- Task-layer constraints checked every tick including reset: formation radius
  `max_i ||p_i - centroid|| <= 11.0`; corridor band `|y - lane_y| <= 20.0`;
  task success = world success (all alive within moving target radius) and no
  formation/corridor violation.
- Policies: independent PD, generic separation-aware PD, moving-formation
  teacher, hover, per-seed random.
- Formal evaluation: fresh seeds `490150–490169`; replay moving teacher seed
  490150; no learned baseline in this task audit; no benchmark freeze.
- Frozen `drone-v0.1` untouched; world defaults/canonical collision unchanged.

## Gates

| Gate | Threshold |
|---|---|
| H1 collision active | independent collisions ≥0.80, task success ≤0.20 |
| H2 teacher success | task ≥0.80, world ≥0.80, collisions ≤0.05 |
| H3 teacher constraints | formation violations ≤0.05, corridor violations ≤0.05 |
| H4 teacher gap | teacher task success ≥ independent +0.60 |
| H5 hover/random fail | both task success ≤0.20 |
| H6 teacher separation margin | min min separation ≥4 × collision radius (4.0) |
| H7 avoidance fails task | separation_aware task success ≤0.20, violation rate ≥0.80 |
| H8 replay/hash | exact |
| H9 cost | seeds/steps/velocity/radius/policies reported |

## Freeze rule

- All gates pass: moving-formation convoy task audit valid; no benchmark
  freeze.
- H1 fail: collision does not trigger; fix/test core before task.
- H2/H3/H6 fail: teacher/constraints invalid; report honestly, do not tune on
  formal seeds.
- H4/H5/H7 fail: task does not discriminate formation teacher from
  independent/avoidance/hover/random; report honestly.
- H8/H9 fail: determinism/reporting issue; fix before interpreting.
- Do not tune geometry, target velocity, limits, gains, rotation steps, formal
  seeds, or world defaults on test; do not freeze a benchmark.

## Do not

- Add learned baselines or benchmark freeze here.
- Change default world behavior, canonical collision, or frozen `drone-v0.1`.
- Mix drone and factory scores.
