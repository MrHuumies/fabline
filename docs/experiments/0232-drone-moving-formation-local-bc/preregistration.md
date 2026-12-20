# Experiment 0232 — Shared local-view and phase-aware BC/DAgger on moving-formation convoy

- **Status:** preregistered
- **Date:** 2026-12-20
- **Type:** world #2 / learned moving-formation convoy baseline + feature ablation
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_local_bc.py`
- **CLI:** `python -m fabline drone-moving-formation-local-bc`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0115,
  ADR 0116, experiments 0190–0201, 0225, 0231

## Question

Can a shared 17-feature local-view BC/DAgger policy learn the 0231
moving-formation convoy task from the moving-slot teacher under canonical
collision? Does adding canonical phase and target-center features (20-feature
phase-aware view) improve learning over the plain local view?

## Pilot (disclosed)

Pilot eval seeds `500150–500169`; formal seeds `510150–510169` were not
inspected before this pre-registration. Clean training per condition: 20
teacher episodes seeds 31000–31019 + 2 × 20 DAgger episodes seeds
32000–32019 / 33000–33019; same shared 64×64 MLP (StandardScaler,
max_iter 300, random_state 0), sensor range 60; task target velocity `(0.6,0)`
unchanged from 0231. Plain local condition: existing 17-feature per-drone view
(own state/target + 3 other drones relative position/visibility). Phase-aware
ablation adds 3 canonical features: `tick / max_steps`, target-center offset x,
target-center offset y (20 features total).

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
Local DAgger matches teacher success/constraints and score; local BC fails;
phase-aware DAgger is slightly worse (0.95 success, 0.05 collisions, min sep
0.99, more steps/score). Pilot replay local DAgger seed 500150: 378 actions,
exact. All 12 pilot gates pass; formal design/gates stay unchanged and formal
seeds are fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231: four drones swap
  to antipodal slots around a moving target formation (target velocity
  `(0.6,0)` from initial center `(60,lane_y)`); task-layer formation radius ≤11
  and corridor band ±20 every tick including reset; canonical collision radius
  1.0; task success = world success and no violation.
- Primary policy: shared 17-feature local-view BC/DAgger (existing
  `local_observation` contract), sensor range 60, shared 64×64 MLP
  (StandardScaler, max_iter 300, random_state 0), trained under canonical
  collision on 20 teacher + 2 × 20 DAgger episodes seeds
  31000/32000/33000.
- Phase-aware ablation: identical budget/seeds/student loop with 20 features
  (17 local + normalized tick + moving target-center offset x/y).
- Evaluate independent PD, moving teacher, hover, random, local BC, local
  DAgger, phase BC, phase DAgger on fresh formal seeds `510150–510169`.
- Replay: local DAgger (primary) seed 510150; exact canonical state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | teacher task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails | independent task ≤0.20, collisions ≥0.80 |
| H3 local BC weak | local BC task success ≤0.20 |
| H4 local DAgger success | local DAgger task success ≥0.80 and world success ≥0.80 |
| H5 local DAgger constraints | formation violations ≤0.05, corridor violations ≤0.05 |
| H6 local DAgger collision | collisions ≤0.05 |
| H7 local DAgger separation | min min separation ≥4 × collision radius |
| H8 local DAgger over BC | local DAgger task success ≥ local BC +0.40 |
| H9 local DAgger near teacher | local DAgger mean score ≥0.85 × teacher mean score |
| H10 phase ablation valid | phase DAgger task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H11 replay/hash | exact (local DAgger seed 510150) |
| H12 cost | rows/episodes/rounds/seconds reported |

## Freeze rule

- All gates pass: shared local-view BC/DAgger is a valid learned
  moving-formation baseline; phase-aware features reported as ablation; no
  benchmark freeze.
- H1/H2 fail: task/baseline invalid; stop.
- H3–H9 fail: learned baseline claim differs; report honestly without test
  tuning.
- H10 fail: phase ablation differs; report.
- H11/H12 fail: determinism/reporting issue; fix before interpreting.
- Do not tune features, sensor range, hidden size, max_iter, DAgger budget,
  training seeds, target velocity/geometry, or formal seeds on test.

## Do not

- Add benchmark freeze or change frozen `drone-v0.1`.
- Change canonical collision/world defaults or 0231 task contract.
- Retune 0231.
- Mix drone and factory scores.
