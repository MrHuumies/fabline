# Experiment 0218 — Four-drone canonical collision crossing task audit

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / opt-in canonical multi-drone collision task audit
- **Task:** `world.drone.collision-crossing.v1`
- **Code:** `src/fabline/harness/drone_collision_crossing.py`
- **CLI:** `python -m fabline drone-collision-crossing`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0050, ADR 0067, ADR 0094, ADR 0095, ADR 0096,
  experiments 0207–0217

## Question

Does opt-in canonical pair collision work as a real failure for more than two
drones, and can an all-pairs separation-aware policy avoid two simultaneous
opposing crossings? Four drones start on a circle around a seeded center and
swap to antipodal targets; independent PD drives them through the center and
triggers all-pairs collisions, while multi-drone separation-aware PD should
pass around with zero collisions.

## Pilot (disclosed)

The policy gains were chosen on pilot seeds 180150–180169, with a stability
check on 190150–190169; the formal seeds 200150–200169 were not inspected
before this pre-registration. Pilot geometry: 100×100 plane, 4 drones, circle
center ~U(45,55) in both axes, spawn radius ~U(22,28), base angle in
{0, π/4, π/2, 3π/4}, radius 1 canonical collision, 1,500 max steps,
`kp=0.2`, `kd=0.5`, `avoid_radius=35`, `repulsion=3`, `side_gain=4`.

| Policy (180150–180169) | Task success | World success | Collisions | Mean min sep | Min min sep | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.00 | 0.00 | 1.00 | 0.67 | 0.33 | 102.2 | 0.172 |
| separation-aware | 1.00 | 1.00 | 0.00 | 13.75 | 7.80 | 347.0 | 10.344 |
| hover | 0.00 | 0.00 | 0.00 | 35.12 | 31.39 | 1500.0 | 0.000 |

The 190150–190169 stability slice similarly gives independent 0.00 / 1.00
collisions and separation-aware 1.00 / 0 collisions with min min sep 7.82.

## Method

- Task `world.drone.collision-crossing.v1`: seeded four-way antipodal swap on
  a circle; canonical `drone_collision_radius=1.0`; no task-layer separation
  check; task success = world success (all four alive and at targets).
- Policies: independent PD, all-pairs separation-aware PD (repulsion plus
  right-of-heading side force against every other drone), hover, per-seed
  random.
- Formal evaluation: fresh seeds 200150–200169; 1,500 max steps; collision
  rate = any drone dead; report min pairwise separation; replay
  separation-aware seed 200150.
- No change to default world behavior or the two-drone collision-swap task;
  no learned baseline in this slice; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 collision active | independent collision rate ≥0.80 and task success ≤0.20 |
| H2 separation-aware success | task success ≥0.80, world success ≥0.80, collisions ≤0.05 |
| H3 separation gap | separation-aware ≥ independent +0.60 |
| H4 hover/random fail | both task success ≤0.20 |
| H5 separation-aware margin | min min separation ≥4 × collision_radius (4.0) |
| H6 replay/hash | exact |
| H7 cost | seeds/steps/radius/policies reported |

## Freeze rule

- All gates pass: multi-drone canonical collision task audit valid; no
  benchmark freeze.
- H1 fail: collision does not trigger for >2 drones; fix/test core before task.
- H2–H5 fail: all-pairs baseline or geometry invalid; report honestly, do not
  tune on formal seeds.
- H6–H7 fail: determinism/reporting issue; fix before interpreting.
- Do not tune gains, avoid radius, geometry, seeds, task, or world defaults on
  formal evaluation; do not freeze a benchmark.

## Do not

- Change default-config behavior or existing two-drone tasks.
- Add learned baselines or benchmark freeze here.
- Mix drone and factory scores.
