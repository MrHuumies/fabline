# Task card — drone four-drone corridor swap

- **Task ID:** `world.drone.corridor-swap.v1`
- **Version:** 0.1.3
- **Status:** task audit positive (0220); independent PD collides/dies,
  settle-aware separation-aware PD succeeds; shared local-view BC/DAgger
  positive with robust settle-aware teacher (0221: DAgger 1.00 success / 0
  collisions / min sep 6.97; BC fails); geometry robustness mixed (0222:
  interior and edge_lane_low 1.00, edge_lane_high 0.85, zero collisions/min sep
  ≥4.57 all variants; H5 boundary-degradation gate fails, 8/9 gates pass);
  geometry-coverage DAgger mixed (0223: training variants + lane held-outs
  1.00, edge_high 0.60 → 1.00, zero collisions/min sep ≥6.51, heldout_compact_x
  0.30 vs control 0.90, H6 transfer fails, 9/10 gates pass); no benchmark
  freeze; frozen `drone-v0.1` untouched
- **Benchmark scope:** selected for frozen `drone-v0.2` (RFC 0054/ADR 0133/0134; frozen 2026-12-25, tag `drone-v0.2`; formal fresh block passes 9/9 gates)
- **World:** `drone` world #2 (2D point-mass, 4 drones, opt-in collision)
- **Owner:** FABLINE
- **Date:** 2026-12-16
- **RFC:** [`0050-drone-collision.md`](../rfcs/0050-drone-collision.md),
  [`0049-drone-separation.md`](../rfcs/0049-drone-separation.md)
- **ADR:** [`0107-drone-corridor-swap-coverage.md`](../decisions/0107-drone-corridor-swap-coverage.md),
  [`0106-drone-corridor-swap-robustness.md`](../decisions/0106-drone-corridor-swap-robustness.md),
  [`0105-drone-corridor-swap-local-bc.md`](../decisions/0105-drone-corridor-swap-local-bc.md),
  [`0104-drone-corridor-swap.md`](../decisions/0104-drone-corridor-swap.md),
  [`0103-drone-v01-freeze.md`](../decisions/0103-drone-v01-freeze.md),
  [`0096-drone-collision-crossing.md`](../decisions/0096-drone-collision-crossing.md),
  [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

Four drones ride a single seeded horizontal lane: two start on the left
(left-rear and left-front) and two on the right (right-rear and right-front),
and each left/right pair swaps to opposite-side positions across the corridor.
Straight independent PD paths collide in the shared lane and kill the drones;
a settle-aware all-pairs separation-aware policy routes around and settles to
the swapped targets. Canonical collision is opt-in via
`DroneConfig.drone_collision_radius`; default 0.0 preserves existing behavior.

## Contract

- 4 drones; 100×100 plane; no obstacles; max 1,500 steps; target_radius 1.0;
  canonical `drone_collision_radius=1.0`; no task-layer separation check.
- Seeded state: lane `y ~ U(40, 60)`; ordered x starts left-rear `8–16`,
  left-front `24–32`, right-front `68–76`, right-rear `84–92`; drones ordered
  `(left_rear, left_front, right_rear, right_front)` and targets swap each
  pair to its opposite-side position; formal seeds 250150–250169.
- Canonical step: any alive pair at distance ≤1.0 becomes dead (vx=vy=0)
  before success/done; success requires all four alive and within target
  radius.
- Task success = world success; collision rate = any drone dead; report min
  pairwise separation across all six pairs.
- Policies: independent PD, settle-aware all-pairs separation-aware PD
  (`kp=0.2`, `kd=0.5`, avoid radius 25, repulsion 4.0, side gain 4.0, settle
  radius 5.0), hover, per-seed random. Within 5 units of its own target a
  drone stops applying mutual avoidance and settles; moving drones still avoid
  it.
- Replay metadata records collision radius, avoidance/settle parameters, and
  policy; canonical replay hash must match.

## Baselines

| Policy | Rule |
|---|---|
| independent | PD to own target; no mutual avoidance |
| separation_aware | same PD + radial repulsion and right-hand side force against every other drone within avoid radius 25, disabled within 5 units of own target |
| hover | zero action |
| random | per-seed uniform random actions |

## Results — 0220

| Policy | Score | Task success | World success | Collisions | Mean min sep | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.2120 | 0.00 | 0.00 | 1.00 | 0.09 | 0.003 | 136.7 |
| separation-aware | 10.4237 | **1.00** | 1.00 | 0.00 | 9.33 | 7.62 | 486.1 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 14.59 | 9.38 | 1500.0 |
| random | -0.0006 | 0.00 | 0.00 | 0.05 | 6.48 | 0.99 | 1500.0 |

Formal fresh seeds 250150–250169; 80 episodes (20 seeds × 4 policies); replay
exact: seed 250150, 447 actions, hash
`174fe008bf408a24939b8de44e1ce588aa24d17f2c4ac3339086591188131b47`.

## Gates

| Gate | Threshold | 0220 |
|---|---|---|
| H1 collision active | independent collisions ≥0.80, success ≤0.20 | pass, 1.00 / 0.00 |
| H2 separation-aware success | success ≥0.80, world success ≥0.80, collisions ≤0.05 | pass, 1.00 / 1.00 / 0.00 |
| H3 separation gap | ≥ +0.60 | pass, +1.00 |
| H4 hover/random fail | both ≤0.20 | pass, 0.00 / 0.00 |
| H5 separation-aware margin | min sep ≥4 × collision radius | pass, 7.62 |
| H6 replay/hash | exact | pass |
| H7 cost | rows/params reported | pass |

## Learned local baseline — 0221

Shared 17-feature local-view policy (own state/target + 3 other drones within
sensor range 60), trained/evaluated under collision radius 1 on fresh seeds
270150–270169. Teacher uses robust `teacher_settle_radius=7.0` (validation
seed 260165 exposed a rare settle-radius-5 deadlock; a 200-seed validation
sweep gave teacher 0.99 at settle 5 and 1.00 with zero collisions at settle
6–10; geometry/canonical state unchanged).

| Policy (270150–270169) | Score | Task success | World success | Collisions | Mean min sep | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| teacher | 10.4183 | 1.00 | 1.00 | 0.00 | 9.47 | 6.97 | 436.0 |
| local BC | 0.2558 | 0.00 | 0.00 | 1.00 | 0.91 | 0.086 | 1488.0 |
| local DAgger | 10.4181 | **1.00** | 1.00 | 0.00 | 9.59 | 6.97 | 440.0 |

Round 1 is 0.95 success / 0 collisions / min sep 4.62; round 2 is 1.00 /
0 collisions / min sep 6.97. Rows 34,316 → 154,316 → 189,592; 186.1 s; replay
exact: seed 270150, 430 actions, hash
`6361ea5d3b49547f93c3faa872084fbdcf67d999803381ac85b3d29ba5a0ba30`. All 11
0221 gates pass; no benchmark freeze.

## Geometry robustness — 0222 (mixed)

One local DAgger policy trained only on default geometry was evaluated on six
fixed variants over fresh seeds 290150–290169:

| Variant | Teacher | Local BC | Local DAgger | DAgger coll | DAgger min sep |
|---|---:|---:|---:|---:|---:|
| default | 1.00 | 0.05 | 1.00 | 0.00 | 7.23 |
| narrow_lane | 1.00 | 0.00 | 1.00 | 0.00 | 7.24 |
| edge_lane_low | 1.00 | 0.00 | 1.00 | 0.00 | 4.57 |
| edge_lane_high | 1.00 | 0.00 | 0.85 | 0.00 | 6.79 |
| wide_x | 1.00 | 0.00 | 1.00 | 0.00 | 6.77 |
| far_start | 1.00 | 0.00 | 1.00 | 0.00 | 7.36 |

Interior shifts generalize and safety holds (0 collisions, min sep ≥4.57) on
all six variants, but H5 fails: mean edge success 0.925 vs interior 1.00 (gap
0.075) misses `mean edge ≤0.90` and `≥ +0.10`. Independent PD fails all
variants (0.00 / collisions 1.00); local BC mean success 0.0083. 8/9 gates
pass; `positive = false`; mixed result, no tuning on formal seeds. Replay exact:
default variant seed 290150, 472 actions, hash
`bb54d97e7be0e5911640ee2a1fb12947302e5ee5fdda619e4a6205cb3f4cca74`.
Training/eval 364.9 s; rows 34,316 → 189,592. No benchmark freeze.

## Geometry-coverage DAgger — 0223 (mixed)

Control policy trained on default geometry only (20 teacher + 2 × 20 DAgger
episodes seeds 31000/32000/33000; rows 34,316 → 189,592). Coverage policy
trained across the six 0222 training variants (48 teacher + 2 × 48 DAgger
episodes; rows 82,872 → 387,404), same 17-feature local view, sensor range 60,
teacher settle radius 7, collision radius 1. Evaluated on fresh seeds
310150–310169 across the six training variants plus three held-out shifts
(`heldout_lane_low` lane y 24–36, `heldout_lane_high` lane y 64–76,
`heldout_compact_x` default lane with x ranges 12–20 / 28–36 / 64–72 / 80–88):

| Variant | Split | Control DAgger | Coverage BC | Coverage DAgger | Coverage coll | Coverage min sep | Coverage steps |
|---|---|---:|---:|---:|---:|---:|---:|
| default | train | 1.00 | 0.45 | **1.00** | 0.00 | 7.24 | 442.6 |
| narrow_lane | train | 1.00 | 0.45 | **1.00** | 0.00 | 7.27 | 442.5 |
| edge_lane_low | train | 1.00 | 0.40 | **1.00** | 0.00 | 7.62 | 441.3 |
| edge_lane_high | train | 0.60 | 0.15 | **1.00** | 0.00 | 7.89 | 442.8 |
| wide_x | train | 0.95 | 0.40 | **1.00** | 0.00 | 6.51 | 439.6 |
| far_start | train | 0.95 | 0.10 | **1.00** | 0.00 | 6.58 | 442.1 |
| heldout_lane_low | heldout | 1.00 | 0.55 | **1.00** | 0.00 | 7.45 | 442.0 |
| heldout_lane_high | heldout | 1.00 | 0.25 | **1.00** | 0.00 | 7.06 | 443.8 |
| heldout_compact_x | heldout | 0.90 | 0.00 | **0.30** | 0.00 | 7.41 | 1194.3 |

Coverage DAgger reaches 1.00 on all six training variants and both lane
held-outs; `edge_lane_high` rises 0.60 → 1.00 and edge mean 0.80 → 1.00 (+0.20,
H5 pass). On `heldout_compact_x` it drops to 0.30 vs control 0.90, so H6
held-out transfer fails; 9/10 gates pass (`positive = false`). Safety holds
everywhere (0 collisions, min sep ≥6.51); coverage BC mean 0.3056; teacher
1.00 / 0 collisions on every variant; independent PD 0.00 / collisions 1.00.
Training/eval 744.4 s; 6 training + 3 held-out variants × 20 seeds; replay
exact: default seed 310150, 443 actions, hash
`64ba045d296d1803fc921742cd322182dd238b1b3594aeace2d83bfb78f4a7e1`. Mixed
result, no tuning on formal seeds; no benchmark freeze.

## Known pitfalls

- **Settle-aware teacher is task-specific.** Avoiding other drones is disabled
  near a drone's own target; moving drones still avoid settled neighbors. The
  0220 audit used settle radius 5; 0221/0222 use settle radius 7 after
  validation found a rare settle-5 deadlock. Geometry/canonical state are
  unchanged and 0218/0219 tasks are untouched.
- **BC fails; DAgger is required for the corridor baseline.** Local BC collides
  0.95–1.00 across variants and has mean success 0.0083; two DAgger rounds
  reach teacher parity on the default geometry.
- **Geometry robustness is mixed.** Interior shifts stay 1.00 and safety holds
  everywhere, but `edge_lane_high` drops to 0.85 and H5 fails; do not lower the
  gate or retune on formal seeds.
- **Geometry-coverage training fixes the training variants but not held-out
  shape transfer.** Coverage DAgger reaches 1.00 on all six training variants
  and lane shifts, yet drops to 0.30 on `heldout_compact_x` (control 0.90),
  failing H6; safety holds with zero collisions and min sep ≥6.51. Do not
  retune 0223 on formal seeds or add `compact_x` to training and rerun it.
- **BC remains weak/unsafe even with coverage.** Coverage BC mean success
  0.3056 with collisions 0.35–0.90; DAgger is still required.
- **One collision radius, six training variants plus three held-out shifts.**
- **Frozen `drone-v0.1` is untouched.** This task is outside the frozen
  benchmark and requires a future benchmark version for inclusion.
- Not a benchmark; do not mix with factory scores.
- Do not tune gains, settle radius, geometry, formal seeds, task, or world
  defaults on test.

## Next

1. Report the mixed 0222 boundary and 0223 held-out transfer results; do not
   retune either.
2. A held-out-aware/shape-parameterized curriculum or collision-radius sweep
   only with a new pre-registration on fresh seeds.
3. Future benchmark version (`drone-v0.2`) if promoted; do not modify frozen
   `drone-v0.1`.
4. Formation/corridor progression only with a new pre-registration.

## Version

`world.drone.corridor-swap.v1` / 0.1.3. Not a frozen benchmark.
