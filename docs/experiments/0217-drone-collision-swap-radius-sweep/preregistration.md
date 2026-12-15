# Experiment 0217 — Collision-radius safety-margin sweep

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / canonical collision-radius margin diagnostic
- **Task:** `world.drone.collision-swap.v1`
- **Code:** `src/fabline/harness/drone_collision_swap_radius_sweep.py`
- **CLI:** `python -m fabline drone-collision-swap-radius-sweep`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0050, ADR 0067, ADR 0094, ADR 0095, experiments 0207–0216

## Question

How much clearance do independent PD, the separation-aware teacher, and local
BC/DAgger have around the canonical collision radius? At what radius do
teacher and learned policies start colliding, and does independent PD collide
across the sweep?

## Pilot (disclosed)

Fresh eval seeds 170150–170169; default crossing geometry; no collision during
training (teacher avoids all radii tested); local sensor range 60; 20 teacher +
2 × 20 DAgger episodes (seeds 31000 / 32000 / 33000; 74,506 final rows).
Per-seed `min_separation` and `world_success` computed once, then task
success/collision recomputed for canonical collision radii (collision when
min separation ≤ radius).

| Policy | World success | Mean min sep | Min min sep | Max min sep |
|---|---:|---:|---:|---:|
| independent | 1.00 | 0.22 | 0.05 | 0.44 |
| teacher | 1.00 | 11.14 | 9.93 | 12.94 |
| local BC | 0.75 | 9.04 | 1.70 | 13.50 |
| local DAgger | 0.90 | 11.09 | 9.74 | 12.73 |

Task success / collision rate by radius (teacher / local DAgger):
0.25–8: 1.00/0.00 and 0.90/0.00; 10: 0.95/0.05 and 0.80/0.10; 12: 0.10/0.90
and 0.00/0.90. Independent collides 1.00 for radii ≥0.5 (0.65 at 0.25).

## Method

- Task `world.drone.collision-swap.v1`: canonical collision radius varies over
  `(0.25, 0.5, 1.0, 2.0, 5.0, 8.0, 10.0, 12.0)`; base radius 1.0; high marker
  12.
- Train local BC/DAgger as 0211/0215 (11-feature local view, sensor range 60,
  20 teacher + 2 × 20 DAgger episodes, seeds 31000 / 32000 / 33000).
- Evaluate independent, teacher, local BC, local DAgger once per seed with
  collision disabled to cache `min_separation` and `world_success`; for each
  radius, collision = `min_sep <= radius` and task success = `world_success`
  and no collision (exact because failed trajectories cannot succeed later).
- Fresh eval seeds 170150–170169; replay local DAgger with canonical radius 1
  on seed 170150; teacher and independent baselines.
- No change to default world behavior; no learned collision-specific policy;
  no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 independent fails base 1 | collision ≥0.80 and task success ≤0.20 |
| H2 teacher at base 1 | task success ≥0.80 and collisions ≤0.05 |
| H3 local DAgger at base 1 | task success ≥0.80, collisions ≤0.05, min sep ≥1 |
| H4 independent across radii ≥0.5 | collision ≥0.80 and task success ≤0.20 |
| H5 low radii preserved | radii ≤8: teacher and local DAgger task success ≥0.80 |
| H6 high radius degrades | radius 12: teacher/local success ≤0.50, collisions ≥0.50 |
| H7 local DAgger over BC | base 1 task success ≥ BC +0.10 |
| H8 replay/hash | exact |
| H9 cost | rows/seconds/episodes/radii reported |

## Freeze rule

- All gates pass: collision-radius safety margin mapped; no benchmark freeze.
- H1–H3 fail: task/baseline invalid; stop.
- H4–H7 fail: margin claim differs; report honestly without test tuning.
- H8/H9 fail: determinism/reporting issue; fix before interpreting.
- Do not tune radii, base/high markers, sensor range, observation features,
  teacher gains, model/DAgger budgets, eval seeds, or task on test.

## Do not

- Add learned collision-specific policies, new task variants, or benchmark
  freeze.
- Tune on eval seeds.
- Mix drone and factory scores.
