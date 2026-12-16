# Experiment 0219 — Shared local-view BC/DAgger on four-drone collision crossing

- **Status:** complete (**mixed/negative**: local DAgger cuts collisions to 0
  and improves over BC, but misses the success and near-teacher gates; 3 of 11
  gates fail; no benchmark freeze)
- **Date:** 2026-12-16
- **Type:** world #2 / learned multi-drone baseline on canonical collision crossing
- **Task:** `world.drone.collision-crossing.v1`
- **Code:** `src/fabline/harness/drone_collision_crossing_local_bc.py`
- **CLI:** `python -m fabline drone-collision-crossing-local-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0050, ADR 0067, ADR 0096, ADR 0097, experiments 0211–0218

## Result in one paragraph

**Formal 0219 is mixed/negative.** On fresh seeds 220150–220169 under compact
collision-enabled training/evaluation, local DAgger eliminates collisions and
reaches **0.75 task/world success / 0.00 collisions / min separation 5.96 /
score 7.8423 / 655.4 steps**, versus local BC **0.15 success / 0.15 collisions
/ min separation 0.76 / score 1.5550 / 1326.1 steps** and teacher **0.95
success / 0.00 collisions / min separation 7.79 / score 9.8477 / 395.6
steps**. DAgger beats BC by +0.60 success and reduces collisions, but **H4
fails** (0.75 < 0.80 success), **H7 fails** (7.8423 < 0.85 × 9.8477 = 8.3705),
and **H3 fails** (local BC collisions 0.15 > 0.10 despite 0.15 success ≥0.10).
The teacher ceiling on these fresh seeds is 0.95, not 1.00: seed 220162 ends
with mean final distance 1.1521 > target radius 1.0 without colliding (1,500
steps). No gates were lowered and the policy was not retuned on formal seeds;
no benchmark freeze.

## Method

- Task `world.drone.collision-crossing.v1` exactly as 0218: four drones on a
  seeded circle around a center, antipodal targets, canonical collision radius
  1.0, 1,500 max steps, no task-layer separation check.
- Shared factored local observation (17 features): normalized own position,
  velocity, battery, alive flag, target offset (8), plus relative position and
  visibility of each of the other three drones in stable ID order (3 × 3 = 9);
  masked offsets are zero outside sensor range 60.
- Shared MLP policy (StandardScaler + 2×64 MLPRegressor, max_iter 300,
  random_state 0) predicts each drone's 2D action from its local observation.
- Training under canonical collision: 20 teacher episodes seeds 31000–31019,
  then 2 DAgger rounds ×20 episodes seeds 32000–32019 and 33000–33019
  (26,080 → 118,696 → 197,448 rows).
- Baselines: independent PD, teacher, hover, per-seed random, local BC, local
  DAgger.
- Formal evaluation on fresh seeds 220150–220169; replay local DAgger seed
  220150 at collision radius 1.
- No change to world/task defaults; no benchmark freeze.

## Formal results

| Policy | Score | Task success | World success | Collisions | Mean min sep | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.1739 | 0.00 | 0.00 | 1.00 | 0.68 | 0.33 | 97.5 |
| teacher | 9.8477 | 0.95 | 0.95 | 0.00 | 11.75 | 7.79 | 395.6 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 35.46 | 31.17 | 1500.0 |
| random | -0.0373 | 0.00 | 0.00 | 0.00 | 13.26 | 1.24 | 1500.0 |
| local BC | 1.5550 | 0.15 | 0.15 | 0.15 | 5.50 | 0.76 | 1326.1 |
| local DAgger | 7.8423 | 0.75 | 0.75 | 0.00 | 10.43 | 5.96 | 655.4 |

### DAgger rounds

| Round | Rows | Task success | Collisions | Min min sep | Score |
|---:|---:|---:|---:|---:|---:|
| 1 | 118,696 | 0.60 | 0.00 | 7.35 | 6.3277 |
| 2 | 197,448 | 0.75 | 0.00 | 5.96 | 7.8423 |

120 evaluation episodes (20 seeds × 6 policies; 4 drones each) trained/evaluated
in 174.4 s. Replay: seed 220150, 1,500 actions, hash
`50da09e759bb53334c397c5f1797fdfe36939db6361612c204fad39762b3f13c`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | task success ≥0.80, collisions ≤0.05 | **pass**, 0.95 / 0.00 |
| H2 independent fails | success ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 local BC success | success ≥0.10, collisions ≤0.10 | **fail**, 0.15 / 0.15 |
| H4 local DAgger success | task/world success ≥0.80 | **fail**, 0.75 / 0.75 |
| H5 local DAgger collision | collisions ≤0.05 | **pass**, 0.00 |
| H6 local DAgger min separation | min sep ≥4 × collision_radius | **pass**, 5.96 |
| H7 local DAgger near teacher | score ≥0.85 × teacher | **fail**, 7.8423 < 8.3705 |
| H8 local DAgger over BC | success ≥ BC +0.20 | **pass**, +0.60 |
| H9 hover/random fail | both success ≤0.20 | **pass**, 0.00 / 0.00 |
| H10 replay/hash | exact | **pass** |
| H11 cost | rows/rounds/seconds reported | **pass** |

`positive = false`; no benchmark freeze.

## Interpretation

- **Negative/mixed result.** DAgger materially improves over BC and eliminates
  collisions, but it does not reach the 0.80 success gate or the near-teacher
  score gate at this budget. Do not retune the architecture, sensor range,
  DAgger budget, or seeds on this result.
- **Teacher ceiling is 0.95 on these fresh seeds.** Seed 220162 ends with mean
  final distance 1.1521 > 1.0 and no collision after 1,500 steps. The likely
  cause is parked neighbors within the teacher's avoid radius 35 pushing
  target-sitting drones slightly outside the target radius; this is a
  task/teacher equilibrium issue, not a collision. The teacher still passes its
  ≥0.80 gate.
- **BC is both weak and unsafe under canonical collision.** It reaches 0.15
  success and 0.15 collisions (min min sep 0.76), failing H3.
- **DAgger is collision-free but slower/less successful than the teacher.**
  Min separation 5.96 is safely above 4, but 5 of 20 episodes fail to finish.
- **This learned-baseline line is closed at the recorded budget** for the
  canonical collision-crossing task unless a new pre-registration changes the
  task geometry/teacher settle behavior or method.
- **No benchmark freeze.**

## Next

- Do not tune 0219 on formal seeds.
- A future pre-registration could address teacher settling at antipodal targets
  or add a collision-radius sweep / formation variant; this run makes no such
  change.
- No benchmark freeze or expected-summary surface.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-collision-crossing.md`](../../tasks/drone-collision-crossing.md)
- RFC: [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md)
- Raw results: `results/drone-collision-crossing-local-bc/` (ignored)
