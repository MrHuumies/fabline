# Experiment 0225 — Shared local-view BC/DAgger on formation-convoy corridor

- **Status:** complete (**positive learned local-view baseline; negative
  feature-ablation result**: all 12 gates pass; phase-aware extra features add
  no benefit; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-17
- **Type:** world #2 / learned formation-convoy baseline + feature ablation
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy_local_bc.py`
- **CLI:** `python -m fabline drone-formation-convoy-local-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0108, ADR 0109,
  experiments 0221, 0224

## Result in one paragraph

**A shared 17-feature local-view BC/DAgger policy learns the 0224
formation-convoy corridor task, but adding phase and target-center features
gives no benefit.** On fresh seeds 360150–360169, local DAgger reaches **1.00
task/world success / 0.00 collisions / 0.00 formation violations / 0.00
corridor violations / min separation 9.06 / peak formation radius 8.96 (limit
11.0) / 467.3 steps / score 10.3714**, matching the formation teacher (1.00 /
0 / 0 / 0 / min sep 9.31 / peak radius 8.89 / 468.8 steps / 10.3711). Local BC
fails (0.05 task success, 0.40 collisions, 0.95 violations, peak formation
radius 50.89). The 20-feature phase-aware ablation also reaches 1.00
success/0 collisions/0 violations, but is not better (min sep 8.59, peak
formation radius 8.90, 471.3 steps, score 10.3711); phase BC is likewise weak
(0.00 success, 0.90 collisions). Independent PD collides 1.00 and dies;
hover/random fail. All twelve gates pass; replay exact; frozen `drone-v0.1`
untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `350150–350169`; formal seeds `360150–360169` were not
inspected before pre-registration. Both conditions used the same 0224 task
geometry/teacher and budget: 20 teacher episodes seeds 31000–31019 + 2 × 20
DAgger episodes seeds 32000–32019 / 33000–33019; shared 64×64 MLP
(StandardScaler, max_iter 300, random_state 0), sensor range 60; canonical
collision radius 1.

| Policy (350150–350169) | Task succ | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak form rad | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.00 | 0.00 | 1.00 | 0.55 | 0.55 | 0.00 | 0.35 | 17.38 | 110.2 | 0.1213 |
| teacher | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.40 | 8.85 | 469.0 | 10.3713 |
| local BC | 0.05 | 0.05 | 0.65 | 0.90 | 0.80 | 0.85 | 0.17 | 47.52 | 1388.4 | 0.6994 |
| local DAgger | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.20 | 8.98 | 467.0 | 10.3715 |
| phase BC | 0.00 | 0.00 | 0.90 | 1.00 | 1.00 | 1.00 | 0.003 | 63.51 | 1435.7 | 0.1149 |
| phase DAgger | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.24 | 8.99 | 471.0 | 10.3713 |

Pilot rows: local 37,492 → 193,788; phase 37,492 → 193,076; 272.6 s.
Local DAgger round 1 = 1.00 / 0 collisions / 0 violations / min sep 7.77;
round 2 = 1.00 / 0 / 0 / min sep 9.20. Phase round 1 = 1.00 / 0 / 0 / min sep
8.90; round 2 = 1.00 / 0 / 0 / min sep 9.24. **Pilot outcome:** BC fails under
both views; DAgger recovers teacher-level success/constraints under both, and
the phase-aware ablation gives no gain over plain 17-feature local view. The
formal experiment therefore treats local DAgger as the primary baseline and
phase-aware as a control ablation; it does not claim a feature gain. Pilot
results were disclosed before inspecting formal seeds.

## Method

- Task `world.drone.formation-convoy.v1` unchanged from 0224: four drones
  rotate/translate an antipodal formation across a seeded horizontal corridor;
  task-layer formation radius `<=11.0` and corridor band `|y-lane_y|<=20.0`
  every tick including reset; canonical collision radius 1.0; task success =
  world success and no violation.
- Primary policy: shared 17-feature local-view BC/DAgger (own state/target +
  other three drones' relative positions/visibility within sensor range 60),
  same 64×64 MLP, trained under canonical collision on 20 teacher episodes
  seeds 31000–31019 + 2 × 20 DAgger episodes seeds 32000–32019 / 33000–33019.
- Phase-aware ablation: identical budget/seeds/student loop with 20 features
  (17 local + normalized `tick / max_steps` + target-center offset x/y).
- Evaluate independent PD, teacher, hover, per-seed random, local BC, local
  DAgger, phase BC, and phase DAgger on fresh seeds `360150–360169`.
- Replay: local DAgger (primary) seed 360150; exact canonical state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 360150–360169)

| Policy | Score | Task success | World success | Collisions | Violations | Form viol | Corr viol | Min min sep | Peak form radius | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.1143 | 0.00 | 0.00 | 1.00 | 0.50 | 0.50 | 0.00 | 0.34 | 17.38 | 104.7 |
| teacher | 10.3711 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.31 | 8.89 | 468.8 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.97 | 8.89 | 1500.0 |
| random | 0.0082 | 0.00 | 0.00 | 0.35 | 0.95 | 0.95 | 0.80 | 0.02 | 59.64 | 1500.0 |
| local BC | 0.6647 | 0.05 | 0.05 | 0.40 | 0.95 | 0.90 | 0.95 | 0.93 | 50.89 | 1448.8 |
| local DAgger | **10.3714** | **1.00** | **1.00** | **0.00** | **0.00** | **0.00** | **0.00** | 9.06 | 8.96 | 467.3 |
| phase BC | 0.1378 | 0.00 | 0.00 | 0.90 | 1.00 | 1.00 | 1.00 | 0.012 | 60.20 | 1409.6 |
| phase DAgger | 10.3711 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 8.59 | 8.90 | 471.3 |

- Local DAgger round 1: rows 156,496, task 1.00, collisions 0, violations 0,
  min sep 7.12, score 10.3714, 470.1 steps; round 2: rows 193,788, task 1.00,
  collisions 0, violations 0, min sep 9.06, score 10.3714, 467.3 steps.
- Phase DAgger round 1: rows 155,488, task 1.00, collisions 0, violations 0,
  min sep 8.75, score 10.3712, 470.1 steps; round 2: rows 193,076, task 1.00,
  collisions 0, violations 0, min sep 8.59, score 10.3711, 471.3 steps.
- Rows: local teacher 37,492 / final DAgger 193,788; phase teacher 37,492 /
  final 193,076; training/eval 272.5 s. Local DAgger mean min separation 10.00,
  mean max formation radius 7.89, mean final distance 0.6695; teacher mean min
  separation 10.38, mean max formation radius 7.86, final distance 0.7209.
- Replay exact: local DAgger seed 360150, 468 actions, hash
  `6b2ef666fc0aa3e52751300faef8838ff3d666826c1602aa4f983feb71d09a46`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 9.31 |
| H2 independent fails | task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 local BC weak | local BC task success ≤0.20 | **pass**, 0.05 |
| H4 local DAgger success | task ≥0.80, world ≥0.80 | **pass**, 1.00 / 1.00 |
| H5 local DAgger constraints | formation ≤0.05, corridor ≤0.05 | **pass**, 0.00 / 0.00 |
| H6 local DAgger collision | collisions ≤0.05 | **pass**, 0.00 |
| H7 local DAgger separation | min min sep ≥4 | **pass**, 9.06 |
| H8 local DAgger over BC | task ≥ local BC +0.40 | **pass**, 1.00 vs 0.05 (+0.95) |
| H9 local DAgger near teacher | score ≥0.85 × teacher | **pass**, 10.3714 vs 10.3711 |
| H10 phase ablation valid | phase DAgger task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, 1.00 / 0.00 / 0.00 / 0.00 |
| H11 replay/hash | exact | **pass** |
| H12 cost | rows/episodes/rounds/seconds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Shared local-view DAgger learns formation convoy.** The plain 17-feature
  local view reaches teacher-level task/world success, zero collisions, zero
  formation/corridor violations, and min separation 9.06 (above the 4×radius
  gate) without any global observation.
- **BC alone is unsafe; DAgger is necessary.** Local BC succeeds in only 0.05
  of episodes with 0.40 collisions and 0.95 violations (peak formation radius
  50.89); two DAgger rounds eliminate collisions/violations and match teacher.
- **Phase/target-center features add no benefit.** The 20-feature phase-aware
  ablation also succeeds, but does not beat the 17-feature local view on
  separation (8.59 vs 9.06), steps (471.3 vs 467.3), or score (10.3711 vs
  10.3714), and phase BC is weaker. Keep the plain local view as primary; do not
  claim a feature gain.
- **Formation constraints and canonical collision both preserve safety.**
  DAgger policies keep zero collisions and zero formation/corridor violations;
  independent PD collides 1.00; hover/random fail.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report positive local-view baseline and neutral/negative phase-aware
   ablation; do not retune features, budgets, task geometry, or formal seeds.
2. Formation geometry/radius robustness or moving-formation extension requires
   a new pre-registration.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-formation-convoy.md`](../../tasks/drone-formation-convoy.md)
- ADR: [`../../decisions/0109-drone-formation-convoy-local-bc.md`](../../decisions/0109-drone-formation-convoy-local-bc.md)
- RFCs: [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md)
- Raw results: `results/drone-formation-convoy-local-bc/` (ignored)
