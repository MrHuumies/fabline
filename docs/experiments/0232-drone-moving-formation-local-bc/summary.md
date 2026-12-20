# Experiment 0232 — Shared local-view and phase-aware BC/DAgger on moving-formation convoy

- **Status:** complete (**positive learned local-view baseline + neutral
  phase-aware feature ablation**: all 12 gates pass; plain 17-feature local
  DAgger 1.00 task/world success matching the moving teacher; local BC fails;
  20-feature phase-aware ablation also 1.00 but adds no meaningful gain; no
  benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-20
- **Type:** world #2 / learned moving-formation convoy baseline + feature ablation
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_local_bc.py`
- **CLI:** `python -m fabline drone-moving-formation-local-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0115,
  ADR 0116, experiments 0190–0201, 0225, 0231

## Result in one paragraph

**A shared 17-feature local-view BC/DAgger policy learns the 0231
moving-formation convoy task, while adding phase/target-center features is
neutral.** On fresh seeds 510150–510169, local DAgger reaches **1.00 task/world
success / 0.00 collisions / 0.00 formation violations / 0.00 corridor
violations / min separation 9.90 / peak formation radius 10.53 (limit 11.0) /
376.4 steps / score 10.2617**, matching the moving-slot teacher (1.00 / 0 / 0
/ 0 / min sep 10.12 / peak radius 10.05 / 374.8 steps / 10.2616). Local BC
fails (0.00 task/world success, 0.80 collisions, 1.00 formation/corridor
violations, peak formation radius 76.24, min sep 0.04). The 20-feature
phase-aware ablation also succeeds (1.00 success/0 collisions/0 violations,
min sep 10.00, peak radius 10.39, 373.9 steps, score 10.2615), but does not
meaningfully beat the plain local view; phase BC also fails (0.00 success,
0.90 collisions). Independent PD collides 1.00 and dies; hover/random fail.
All twelve gates pass; replay exact; frozen `drone-v0.1` untouched; no
benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `500150–500169`; formal seeds `510150–510169` were not
inspected before pre-registration. Both conditions used the 0231 task
geometry/teacher and budget: 20 teacher episodes seeds 31000–31019 + 2 × 20
DAgger episodes seeds 32000–32019 / 33000–33019; shared 64×64 MLP
(StandardScaler, max_iter 300, random_state 0), sensor range 60; canonical
collision radius 1; target velocity `(0.6, 0)`.

| Policy (500150–500169) | Score | Task succ | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak form rad | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.0689 | 0.00 | 0.00 | 1.00 | 0.25 | 0.25 | 0.00 | 0.35 | 11.26 | 84.4 |
| moving_teacher | 10.2615 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.20 | 10.01 | 374.7 |
| hover | -0.2347 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.21 | 8.96 | 1500.0 |
| random | -0.2459 | 0.00 | 0.00 | 0.20 | 1.00 | 1.00 | 0.85 | 0.07 | 50.23 | 1500.0 |
| local BC | 0.0067 | 0.00 | 0.00 | 0.55 | 1.00 | 1.00 | 1.00 | 0.39 | 71.60 | 1493.7 |
| local DAgger | **10.2617** | **1.00** | **1.00** | **0.00** | **0.00** | **0.00** | **0.00** | 9.91 | 10.81 | 376.9 |
| phase BC | -0.0609 | 0.00 | 0.00 | 0.90 | 1.00 | 1.00 | 1.00 | 0.003 | 76.21 | 1386.0 |
| phase DAgger | 9.7605 | 0.95 | 0.95 | 0.05 | 0.00 | 0.00 | 0.00 | 0.99 | 10.34 | 430.3 |

Pilot rows: local 30,000 → 176,500; phase 30,000 → 171,316; pilot 221.9 s.
Local DAgger matched teacher success/constraints and score; local BC failed;
phase-aware DAgger was slightly worse in the pilot (0.95 success, 0.05
collisions, min sep 0.99, more steps). Pilot replay local DAgger seed 500150:
378 actions, exact. All 12 pilot gates passed; formal design/gates stayed
unchanged and formal seeds were fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231: four drones swap
  to antipodal slots around a moving target formation (target velocity
  `(0.6,0)` from initial center `(60,lane_y)`); task-layer formation radius ≤11
  and corridor band ±20 every tick including reset; canonical collision radius
  1.0; task success = world success and no formation/corridor violation.
- Primary policy: shared 17-feature local-view BC/DAgger (existing
  `local_observation` contract), sensor range 60, shared 64×64 MLP
  (StandardScaler, max_iter 300, random_state 0), trained under canonical
  collision on 20 teacher episodes seeds 31000–31019 + 2 × 20 DAgger episodes
  seeds 32000–32019 / 33000–33019.
- Phase-aware ablation: identical budget/seeds/student loop with 20 features
  (17 local + normalized tick + moving target-center offset x/y).
- Evaluate independent PD, moving teacher, hover, random, local BC, local
  DAgger, phase BC, and phase DAgger on fresh seeds `510150–510169`.
- Replay: local DAgger (primary) seed 510150; exact canonical state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 510150–510169)

| Policy | Score | Task success | World success | Collisions | Violations | Form viol | Corr viol | Min min sep | Peak form rad | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.0758 | 0.00 | 0.00 | 1.00 | 0.25 | 0.25 | 0.00 | 0.42 | 11.16 | 92.5 |
| moving_teacher | 10.2616 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.12 | 10.05 | 374.8 |
| hover | -0.2335 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.13 | 8.99 | 1500.0 |
| random | -0.2261 | 0.00 | 0.00 | 0.30 | 1.00 | 1.00 | 0.85 | 0.82 | 50.14 | 1500.0 |
| local BC | 0.0112 | 0.00 | 0.00 | 0.80 | 1.00 | 1.00 | 1.00 | 0.04 | 76.24 | 1494.8 |
| local DAgger | **10.2617** | **1.00** | **1.00** | **0.00** | **0.00** | **0.00** | **0.00** | 9.90 | 10.53 | 376.4 |
| phase BC | -0.0798 | 0.00 | 0.00 | 0.90 | 1.00 | 1.00 | 1.00 | 0.00 | 76.48 | 1365.5 |
| phase DAgger | 10.2615 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.00 | 10.39 | 373.9 |

- Rows: local teacher 30,000 / final DAgger 176,500; phase teacher 30,000 /
  final 171,316; training/eval 216.9 s. Local DAgger mean min separation
  10.9642, mean max formation radius 9.248, mean final distance 0.7931; teacher
  mean min separation 11.337, mean max formation radius 8.9616, mean final
  distance 0.8092. Phase DAgger mean min separation 11.1675, mean max
  formation radius 9.1213, mean final distance 0.8282.
- Replay exact: local DAgger seed 510150, 377 actions, hash
  `dafd04679b0e22763f4d75210878e2c5f0184aaf909588501a0d0a52f2bc7ecb`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 10.12 |
| H2 independent fails | task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 local BC weak | local BC task success ≤0.20 | **pass**, 0.00 |
| H4 local DAgger success | task ≥0.80, world ≥0.80 | **pass**, 1.00 / 1.00 |
| H5 local DAgger constraints | formation ≤0.05, corridor ≤0.05 | **pass**, 0.00 / 0.00 |
| H6 local DAgger collision | collisions ≤0.05 | **pass**, 0.00 |
| H7 local DAgger separation | min min sep ≥4 | **pass**, 9.90 |
| H8 local DAgger over BC | task ≥ local BC +0.40 | **pass**, 1.00 vs 0.00 (+1.00) |
| H9 local DAgger near teacher | score ≥0.85 × teacher | **pass**, 10.2617 vs 10.2616 |
| H10 phase ablation valid | phase DAgger task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, 1.00 / 0.00 / 0.00 / 0.00 |
| H11 replay/hash | exact | **pass** |
| H12 cost | rows/episodes/rounds/seconds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Shared local-view DAgger learns moving-formation convoy.** The plain
  17-feature local view reaches teacher-level task/world success, zero
  collisions and zero formation/corridor violations, min separation 9.90
  (well above the 4×radius gate), and score 10.2617 versus teacher 10.2616.
- **BC alone fails; DAgger is necessary.** Local BC scores 0.00 success with
  0.80 collisions and 1.00 formation/corridor violations (peak formation radius
  76.24); two DAgger rounds eliminate collisions/violations and reach 1.00.
- **Phase-aware features are neutral, not a claimed gain.** The 20-feature
  ablation also reaches 1.00 with zero collisions/violations; its formal
  differences are tiny and mixed (min sep 10.00 vs 9.90, peak 10.39 vs 10.53,
  steps 373.9 vs 376.4, score 10.2615 vs 10.2617 vs teacher 10.2616). The pilot
  phase DAgger was weaker (0.95 success, 0.05 collisions, min sep 0.99), so
  phase features are not promoted as an improvement; keep the plain local view
  primary.
- **Formation and collision constraints both discriminate.** Independent PD
  collides 1.00 and dies; generic avoidance was already shown failing the task
  in 0231; hover/random fail; local/phase BC collide 0.80/0.90.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report positive local-view baseline and neutral phase-aware ablation; do not
   retune features, budgets, task geometry, target velocity, or formal seeds.
2. Robustness axes for moving-formation convoy (geometry/velocity shifts,
   actuation delay, observation noise) require fresh pre-registrations.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- ADR: [`../../decisions/0116-drone-moving-formation-local-bc.md`](../../decisions/0116-drone-moving-formation-local-bc.md)
- RFCs: [`../../rfcs/0048-drone-moving-targets.md`](../../rfcs/0048-drone-moving-targets.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- Raw results: `results/drone-moving-formation-local-bc/` (ignored)
