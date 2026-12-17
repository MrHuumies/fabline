# Experiment 0224 — Four-drone formation-convoy corridor task audit

- **Status:** complete (positive scripted formation-convoy task audit; all 9
  gates pass; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-17
- **Type:** world #2 / formation-convoy corridor task audit
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy.py`
- **CLI:** `python -m fabline drone-formation-convoy`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0103, ADR 0108,
  experiments 0216–0223

## Result in one paragraph

**A four-drone formation convoy corridor task is valid under canonical
collision with explicit task-layer formation and corridor constraints.** On
fresh seeds 340150–340169, the slot-tracking formation teacher reaches **1.00
task/world success / 0.00 collisions / 0.00 formation violations / 0.00
corridor violations / min separation 9.43 / peak formation radius 8.85 (limit
11.0) / 468.8 steps / score 10.3714**. Independent PD collides in **1.00** of
episodes (task/world 0.00, min sep 0.32, peak formation radius 17.27). The
generic separation-aware baseline avoids some collisions (collision 0.20,
world success 0.25) but violates the formation radius and corridor band in
**1.00** of episodes (task success 0.00, peak formation radius 22.49), showing
the formation constraint is doing real discrimination beyond avoidance. Hover
and random fail (0.00 task success). All nine gates pass; replay exact; no
learned baseline yet; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `330150–330169`; stability slice `335150–335169`;
formal seeds `340150–340169` were not inspected before pre-registration.
Geometry: seeded lane center `y ~ U(40,60)`, formation radius `~ U(7,9)`,
base angle in `{0, π/4}`, start center `(24, lane_y)`, target center
`(76, lane_y)`, antipodal target slots. Task-layer constraints: formation
radius `<=11.0` and corridor band `|y - lane_y| <=20.0` every tick including
reset; canonical collision radius 1.0; task success = world success and no
formation/corridor violation.

| Policy (330150–330169) | Task succ | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak form rad | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.00 | 0.00 | 1.00 | 0.60 | 0.60 | 0.00 | 0.35 | 17.38 | 115.1 |
| separation_aware | 0.00 | 0.30 | 0.05 | 1.00 | 1.00 | 1.00 | 0.92 | 23.68 | 1377.4 |
| formation_teacher | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.41 | 8.94 | 468.9 |
| hover | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.07 | 8.94 | 1500.0 |
| random | 0.00 | 0.00 | 0.25 | 1.00 | 1.00 | 0.85 | 0.94 | 44.12 | 1500.0 |

Pilot replay formation teacher seed 330150: 468 actions, exact; 13.0 s. The
stability slice `335150–335169` gave teacher 1.00 / 0 collisions / 0
violations / min sep 9.28 / peak formation radius 8.85 / 468.8 steps;
independent 0.00 / collisions 1.00; separation_aware 0.00 task (world 0.35,
collisions 0.25, violations 1.00); hover/random 0.00; all gates passed; replay
seed 335150, 471 actions, exact.

## Method

- Task `world.drone.formation-convoy.v1`: four drones at a seeded diamond/cross
  formation around `(24, lane_y)` with radius `U(7,9)`, targets antipodal
  around `(76, lane_y)` on the same lane center; 1,500 max steps; target
  radius 1.0; canonical `drone_collision_radius=1.0`; no new canonical state;
  default world behavior unchanged.
- Task-layer constraints checked every tick including reset:
  - formation radius `<= 11.0` (max distance of any drone to formation
    centroid);
  - corridor band `|y - lane_y| <= 20.0` for every drone.
  Task success = world success (all alive and at targets) and no
  formation/corridor violation; report separate violation rates, min pairwise
  separation, peak formation radius, steps, score, final distance.
- Policies: independent PD (`kp=0.2`, `kd=0.5`), generic separation-aware PD
  (avoid radius 25, repulsion 4.0, side gain 4.0, settle radius 5.0),
  formation-tracking teacher (`FormationConvoyPD`, smoothstep rotation and
  translation over 420 steps), hover, per-seed random.
- Formal evaluation: fresh seeds `340150–340169` (100 episodes: 20 × 5
  policies); replay formation teacher seed 340150; no learned baseline in this
  slice; no benchmark freeze.

## Formal results (fresh seeds 340150–340169)

| Policy | Score | Task success | World success | Collisions | Violations | Formation viol | Corridor viol | Min min sep | Peak form radius | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.1086 | 0.00 | 0.00 | 1.00 | 0.45 | 0.45 | 0.00 | 0.32 | 17.27 | 99.7 |
| separation_aware | 2.8609 | 0.00 | 0.25 | 0.20 | 1.00 | 1.00 | 1.00 | 0.87 | 22.49 | 1358.3 |
| formation_teacher | **10.3714** | **1.00** | **1.00** | **0.00** | **0.00** | **0.00** | **0.00** | 9.43 | 8.85 | 468.8 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.09 | 8.85 | 1500.0 |
| random | -0.0071 | 0.00 | 0.00 | 0.25 | 1.00 | 1.00 | 0.75 | 0.04 | 46.62 | 1500.0 |

Formation teacher mean min separation 10.54 (min 9.43), mean max formation
radius 7.98 (peak 8.85 vs limit 11.0), mean final distance 0.7211. Replay
exact: seed 340150, 470 actions, hash
`25c473f2ef062a16312c6f39d59a031f3544c7976a867fa91e73870265c910df`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 collision active | independent collisions ≥0.80, task success ≤0.20 | **pass**, 1.00 / 0.00 |
| H2 formation teacher success | task ≥0.80, world ≥0.80, collisions ≤0.05 | **pass**, 1.00 / 1.00 / 0.00 |
| H3 formation constraint | teacher formation violations ≤0.05, corridor violations ≤0.05 | **pass**, 0.00 / 0.00 |
| H4 formation gap | teacher task ≥ independent +0.60 | **pass**, 1.00 vs 0.00 (+1.00) |
| H5 hover/random fail | both task success ≤0.20 | **pass**, 0.00 / 0.00 |
| H6 teacher separation margin | min min sep ≥4 × collision radius | **pass**, 9.43 |
| H7 replay/hash | exact | **pass** |
| H8 cost | seeds/steps/radius/policies reported | **pass** |
| H9 avoidance fails task | separation_aware task success ≤0.20, violations ≥0.80 | **pass**, 0.00 / 1.00 |

`positive = true`; no benchmark freeze.

## Interpretation

- **Formation convoy corridor is a valid new task axis.** Four drones execute a
  full rotating formation translation across the corridor; the slot-tracking
  teacher stays inside the formation-radius limit (peak 8.85 < 11.0), corridor
  band (0 violations), and separation margin (min 9.43 > 4.0) with zero
  collisions.
- **Canonical collision discriminates independent PD.** Independent paths to
  antipodal target slots collide in every episode and die.
- **The task-layer formation constraint adds discrimination beyond avoidance.**
  Generic separation-aware PD avoids some collisions and reaches world success
  in 0.25 of episodes, but breaks the formation radius/corridor band in every
  episode (peak formation radius 22.49) and has 0.00 task success.
- **Hover and random fail.** Random also causes collisions/violations.
- **No learned baseline yet.** A follow-up needs a shared local/phase-aware
  observation or formation-slot features because the teacher action depends on
  progress phase; scripted audit only here.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report the positive scripted task audit; do not tune geometry, limits,
   gains, rotation steps, or formal seeds.
2. Pre-register a learned formation-convoy baseline (e.g., shared local-view
   BC/DAgger with progress/phase or formation-slot features) if promoted.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-formation-convoy.md`](../../tasks/drone-formation-convoy.md)
- ADR: [`../../decisions/0108-drone-formation-convoy.md`](../../decisions/0108-drone-formation-convoy.md)
- RFCs: [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md)
- Raw results: `results/drone-formation-convoy/` (ignored)
