# Experiment 0218 — Four-drone canonical collision crossing task audit

- **Status:** complete (positive multi-drone canonical collision task audit;
  all gates pass; no benchmark freeze)
- **Date:** 2026-12-16
- **Type:** world #2 / opt-in canonical multi-drone collision task audit
- **Task:** `world.drone.collision-crossing.v1`
- **Code:** `src/fabline/harness/drone_collision_crossing.py`
- **CLI:** `python -m fabline drone-collision-crossing`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0050, ADR 0067, ADR 0094, ADR 0095, ADR 0096,
  experiments 0207–0217

## Result in one paragraph

**Opt-in canonical collision triggers for more than two drones, and an
all-pairs separation-aware policy avoids a simultaneous four-way crossing.**
On fresh formal seeds 200150–200169 with `drone_collision_radius=1.0`,
independent PD collides in **1.00 of episodes** (task 0.00, world 0.00, min
separation 0.31, mean steps 99.5). All-pairs separation-aware PD reaches
**1.00 task success / 1.00 world success / 0.00 collisions / min separation
7.81 / 342.9 steps / 10.3433 score**. Hover and random both score 0.00 task
success; random had one all-pairs collision episode (collision rate 0.05).
All seven gates pass; replay exact; no benchmark freeze.

## Method

- Task `world.drone.collision-crossing.v1`: four drones start on a circle
  centered at seeded `center_x`, `center_y ~ U(45, 55)` with spawn radius
  `~ U(22, 28)` and base angle in `{0, π/4, π/2, 3π/4}`, spaced 90° apart.
  Each target is the antipodal point, so all four straight-line paths pass
  through the center.
- Canonical collision radius 1.0; no task-layer separation check; task success
  = world success (all four alive and within target radius).
- Policies: independent PD; all-pairs separation-aware PD (`kp=0.2`, `kd=0.5`,
  avoid radius 35, repulsion 3.0, side gain 4.0, using right-of-heading side
  force plus repulsion against every other drone); hover; per-seed random.
- Pilot gating: gains selected on 180150–180169 with a stability check on
  190150–190169; formal fresh seeds 200150–200169 were not inspected before
  pre-registration.
- Replay separation-aware seed 200150 with canonical radius 1; no changes to
  default world behavior or the two-drone collision-swap task.
- No learned baseline in this slice; no benchmark freeze.

## Formal results

| Policy | Score | Task success | World success | Collisions | Mean min sep | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.1718 | 0.00 | 0.00 | 1.00 | 0.67 | 0.31 | 99.5 |
| separation-aware | 10.3433 | **1.00** | 1.00 | 0.00 | 12.82 | 7.81 | 342.9 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 35.03 | 31.23 | 1500.0 |
| random | -0.0340 | 0.00 | 0.00 | 0.05 | 14.22 | 0.99 | 1500.0 |

80 episodes (20 seeds × 4 policies); 4 drones per episode. Replay: seed
200150, 322 actions, hash
`4adc33088274f1bfef97f530fce8e606980bd91cf7bba8108979c2bd36ec7ec4`.
Final mean distance: independent 25.24, separation-aware 0.98, hover 49.53,
random 54.34.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 collision active | independent collisions ≥0.80, success ≤0.20 | **pass**, 1.00 / 0.00 |
| H2 separation-aware success | success ≥0.80, world success ≥0.80, collisions ≤0.05 | **pass**, 1.00 / 1.00 / 0.00 |
| H3 separation gap | sep-aware ≥ independent +0.60 | **pass**, +1.00 |
| H4 hover/random fail | both success ≤0.20 | **pass**, 0.00 / 0.00 |
| H5 separation-aware margin | min sep ≥4 × collision radius | **pass**, 7.81 ≥ 4 |
| H6 replay/hash | exact | **pass** |
| H7 cost | seeds/steps/radius/policies reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **All-pairs collision handles four drones.** Independent paths meet at the
  center and kill all four in every episode (mean min separation 0.67, min
  0.31); the canonical all-pairs mechanism is not limited to a single
  two-drone pair.
- **All-pairs avoidance scales beyond two drones.** Extending the 0207
  repulsion + side-force rule to every other drone succeeds 1.00 with min
  separation 7.81, comfortably above 4× collision radius. The gains differ
  from the two-drone task (`avoid_radius=35`, `repulsion=3`, `side_gain=4` vs
  60/1/3), so the two policies are not directly interchangeable.
- **Random still fails but can collide.** Random task success is 0.00 with one
  collision episode (0.05).
- **No learned multi-drone baseline or formation physics.** This is a
  scripted task audit; learned 4-drone policies and formation/corridor tasks
  remain open.
- **No benchmark freeze.**

## Next

1. Learned multi-drone collision-crossing baseline under local views.
2. Collision-radius sweep or larger-n crossing variant under RFC 0050.
3. Do not tune gains, avoid radius, geometry, formal seeds, task, or default
   world behavior on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-collision-crossing.md`](../../tasks/drone-collision-crossing.md)
- RFC: [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md)
- Raw results: `results/drone-collision-crossing/` (ignored)
