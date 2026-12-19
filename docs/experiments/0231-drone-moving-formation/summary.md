# Experiment 0231 — Four-drone moving-formation convoy task audit

- **Status:** complete (positive scripted moving-formation convoy task audit;
  all 9 gates pass; no learned baseline yet; no benchmark freeze; frozen
  `drone-v0.1` untouched)
- **Date:** 2026-12-19
- **Type:** world #2 / moving-formation convoy task audit
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation.py`
- **CLI:** `python -m fabline drone-moving-formation`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0115,
  experiments 0190–0201, 0224, 0230

## Result in one paragraph

**A four-drone moving-formation convoy task is valid under existing moving
targets (RFC 0048) and opt-in canonical collision.** On fresh seeds
490150–490169, the moving-slot formation teacher reaches **1.00 task/world
success / 0.00 collisions / 0.00 formation violations / 0.00 corridor
violations / min separation 9.94 / peak formation radius 9.88 (limit 11.0) /
374.9 steps / score 10.2617**. Independent PD collides in **1.00** of episodes
(task/world 0.00, min sep 0.35, peak formation radius 11.26). Generic
separation-aware avoidance fails completely (task/world 0.00, collisions 0.85,
violations 1.00, formation violations 1.00, corridor violations 1.00, min sep
0.002, peak formation radius 23.13), showing the formation/corridor constraint
discriminates beyond collision avoidance. Hover and random fail (0.00 task
success; random collisions 0.25, violations 1.00, peak 60.44; hover score
−0.235 because moving targets recede). All nine gates pass; replay exact; no
learned baseline yet; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `480150–480169`; formal seeds `490150–490169` were not
inspected before pre-registration. Geometry: lane center `y ~ U(40,60)`,
formation radius `~ U(7,9)`, base angle `{0, π/4}`, start center `(24,
lane_y)`, target center initially `(60, lane_y)` with constant target velocity
`(0.6, 0)` world units/s (RFC 0048 moving targets); targets are antipodal slots
around the moving target center. Task-layer constraints: formation radius
≤11.0 and corridor band ±20 every tick including reset; canonical collision
radius 1.0; task success = world success and no formation/corridor violation.

| Policy (480150–480169) | Task succ | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak form rad | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.00 | 0.00 | 1.00 | 0.35 | 0.35 | 0.00 | 0.33 | 11.26 | 109.0 | 0.0897 |
| separation_aware | 0.00 | 0.00 | 0.40 | 1.00 | 1.00 | 1.00 | 0.01 | 24.77 | 1487.2 | 0.2270 |
| moving_teacher | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.00 | 10.03 | 375.0 | 10.2616 |
| hover | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.00 | 8.98 | 1500.0 | -0.2322 |
| random | 0.00 | 0.00 | 0.25 | 1.00 | 1.00 | 0.90 | 0.94 | 52.27 | 1500.0 | -0.2288 |

Pilot replay moving teacher seed 480150: 374 actions, exact; 14.2 s; all nine
pilot gates passed. Formal design/gates stayed unchanged and formal seeds were
fresh.

## Method

- Task `world.drone.moving-formation.v1`: four drones start at seeded
  diamond/cross formation around `(24, lane_y)`; targets are antipodal slots
  around moving target center initially `(60, lane_y)` with constant velocity
  `(0.6, 0)`; max 1,500 steps; target radius 1.0; canonical collision radius
  1.0; `DroneState.target_velocities` carries moving-target contract; no new
  canonical state.
- Task-layer constraints every tick including reset: formation radius ≤11.0
  (max distance to centroid), corridor band `|y-lane_y|≤20.0`; task success =
  world success (all alive within moving target radius) and no violation.
- Policies: independent PD (`kp=0.2`, `kd=0.5`), generic separation-aware PD
  (avoid radius 25, repulsion 4, side gain 4, settle radius 5), moving-slot
  formation teacher (smoothstep rotation/translation toward moving target
  center with target-velocity feedforward, rotation_steps 420), hover,
  per-seed random.
- Formal evaluation fresh seeds `490150–490169`; replay moving teacher seed
  490150; no learned baseline; no benchmark freeze.

## Formal results (fresh seeds 490150–490169)

| Policy | Score | Task success | World success | Collisions | Violations | Form viol | Corr viol | Min min sep | Peak form rad | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.0621 | 0.00 | 0.00 | 1.00 | 0.10 | 0.10 | 0.00 | 0.35 | 11.26 | 76.1 |
| separation_aware | 0.2240 | 0.00 | 0.00 | 0.85 | 1.00 | 1.00 | 1.00 | 0.002 | 23.13 | 1461.8 |
| moving_teacher | **10.2617** | **1.00** | **1.00** | **0.00** | **0.00** | **0.00** | **0.00** | 9.94 | 9.88 | 374.9 |
| hover | -0.2350 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.95 | 8.84 | 1500.0 |
| random | -0.2310 | 0.00 | 0.00 | 0.25 | 1.00 | 1.00 | 0.75 | 0.31 | 60.44 | 1500.0 |

Teacher mean min separation 11.20, mean max formation radius 8.85, mean final
distance 0.7979. Replay exact: seed 490150, 375 actions, hash
`c8dec4e3c736961ac73a2395c4c7302456ab0a80b638c3b75784922962f69d97`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 collision active | independent collisions ≥0.80, task success ≤0.20 | **pass**, 1.00 / 0.00 |
| H2 teacher success | task ≥0.80, world ≥0.80, collisions ≤0.05 | **pass**, 1.00 / 1.00 / 0.00 |
| H3 teacher constraints | formation violations ≤0.05, corridor violations ≤0.05 | **pass**, 0.00 / 0.00 |
| H4 teacher gap | teacher task ≥ independent +0.60 | **pass**, 1.00 vs 0.00 (+1.00) |
| H5 hover/random fail | both task success ≤0.20 | **pass**, 0.00 / 0.00 |
| H6 teacher separation margin | min min sep ≥4 × collision radius | **pass**, 9.94 |
| H7 avoidance fails task | separation_aware task ≤0.20, violations ≥0.80 | **pass**, 0.00 / 1.00 |
| H8 replay/hash | exact | **pass** |
| H9 cost | seeds/steps/velocity/radius/policies reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Moving-formation convoy is a valid new task axis.** Existing RFC 0048
  target velocities plus canonical collision and task-layer formation/corridor
  constraints give a moving target task distinct from static formation convoy.
- **Moving-slot teacher succeeds cleanly.** Smoothstep rotation/translation
  toward the moving target center with velocity feedforward reaches 1.00 with
  zero collisions/violations, min sep 9.94, peak formation radius 9.88, 374.9
  steps.
- **Collision and formation constraints both discriminate.** Independent PD
  collides 1.00; generic separation-aware avoidance collides 0.85 and violates
  formation/corridor constraints 1.00 (peak formation radius 23.13), so neither
  collision avoidance nor trivial policies solve the task.
- **Hover score is negative** because the moving targets recede during the
  1,500-step horizon; hover/random fail task success.
- **No learned moving-formation baseline yet.** A follow-up should pre-register
  a shared local/phase-aware or moving-target-aware BC/DAgger baseline on fresh
  seeds.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report positive scripted moving-formation task audit; do not tune geometry,
   target velocity, limits, gains, rotation steps, or formal seeds.
2. Pre-register a learned moving-formation baseline on fresh seeds.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- ADR: [`../../decisions/0115-drone-moving-formation.md`](../../decisions/0115-drone-moving-formation.md)
- RFCs: [`../../rfcs/0048-drone-moving-targets.md`](../../rfcs/0048-drone-moving-targets.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- Raw results: `results/drone-moving-formation/` (ignored)
