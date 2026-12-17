# Experiment 0225 — Shared local-view BC/DAgger on formation-convoy corridor

- **Status:** preregistered
- **Date:** 2026-12-17
- **Type:** world #2 / learned formation-convoy baseline + feature ablation
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy_local_bc.py`
- **CLI:** `python -m fabline drone-formation-convoy-local-bc`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0108, ADR 0109,
  experiments 0221, 0224

## Question

Can a shared 17-feature local-view BC/DAgger policy learn the 0224
formation-convoy corridor task from the slot-tracking formation teacher under
canonical collision? Does adding canonical phase and target-center features
(20-feature phase-aware view) improve learning over the plain local view?

## Pilot (disclosed)

Pilot eval seeds `350150–350169`; formal seeds `360150–360169` were not
inspected before this pre-registration. Training per condition: 20 teacher
episodes seeds 31000–31019 + 2 × 20 DAgger episodes seeds 32000–32019 /
33000–33019; same shared 64×64 MLP (StandardScaler, max_iter 300,
random_state 0), sensor range 60; task geometry/teacher unchanged from 0224.
Plain local condition uses the existing 17-feature per-drone view (own
state/target + 3 other drones relative position/visibility). Phase-aware
ablation adds 3 canonical features: `tick / max_steps`, target-center offset x,
target-center offset y (20 features total).

| Policy (350150–350169) | Score | Task succ | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak form rad | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.1213 | 0.00 | 0.00 | 1.00 | 0.55 | 0.55 | 0.00 | 0.35 | 17.38 | 110.2 |
| teacher | 10.3713 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.40 | 8.85 | 469.0 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.06 | 8.85 | 1500.0 |
| random | -0.0157 | 0.00 | 0.00 | 0.10 | 1.00 | 1.00 | 0.85 | 0.99 | 48.13 | 1500.0 |
| local BC | 0.6994 | 0.05 | 0.05 | 0.65 | 0.90 | 0.80 | 0.85 | 0.17 | 47.52 | 1388.4 |
| local DAgger | **10.3715** | **1.00** | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.20 | 8.98 | 467.0 |
| phase BC | 0.1149 | 0.00 | 0.00 | 0.90 | 1.00 | 1.00 | 1.00 | 0.003 | 63.51 | 1435.7 |
| phase DAgger | 10.3713 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.24 | 8.99 | 471.0 |

Rows: local teacher 37,492 → final DAgger 193,788; phase 37,492 → 193,076;
pilot 272.6 s. Local DAgger round 1: task 1.00 / collisions 0 / violations 0
/ min sep 7.77 / score 10.3716; round 2: 1.00 / 0 / 0 / 9.20 / 10.3715.
Phase round 1: 1.00 / 0 / 0 / 8.90 / 10.3714; round 2: 1.00 / 0 / 0 / 9.24 /
10.3713. Pilot phase-aware replay seed 350150: 471 actions, exact.

**Pilot outcome:** both BC policies fail (local BC 0.05 task, phase BC 0.00);
DAgger recovers teacher-level success and constraints under both views. The
phase-aware ablation gives **no benefit** over the plain 17-feature local view
(1.00 vs 1.00, min sep 9.24 vs 9.20). The formal experiment therefore treats
the shared 17-feature local-view DAgger policy as the primary baseline and
evaluates phase-aware features as a control ablation; it does not claim a
feature gain. Pilot results are disclosed before inspecting formal seeds.

## Method

- Task contract `world.drone.formation-convoy.v1` unchanged from 0224: four
  drones rotate/translate an antipodal formation across a seeded horizontal
  corridor; task-layer formation radius `<=11.0`, corridor band `|y-lane_y|<=20`
  every tick including reset; canonical collision radius 1.0; task success =
  world success and no violation.
- Primary policy: shared 17-feature local-view BC/DAgger (existing
  `local_observation` contract), sensor range 60, shared 64×64 MLP
  (StandardScaler, max_iter 300, random_state 0), trained under canonical
  collision on 20 teacher episodes + 2 × 20 DAgger episodes seeds
  31000/32000/33000.
- Phase-aware ablation: identical training budget/seeds/student loop with 20
  features (17 local + normalized tick + target-center offset x/y).
- Evaluate independent PD, formation teacher, hover, per-seed random, local BC,
  local DAgger, phase BC, phase DAgger on fresh formal seeds `360150–360169`.
- Replay: local DAgger (primary) on seed 360150; exact canonical state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | teacher task/world success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails | independent task success ≤0.20, collisions ≥0.80 |
| H3 local BC weak | local BC task success ≤0.20 |
| H4 local DAgger success | local DAgger task success ≥0.80 and world success ≥0.80 |
| H5 local DAgger constraints | local DAgger formation violations ≤0.05, corridor violations ≤0.05 |
| H6 local DAgger collision | local DAgger collision rate ≤0.05 |
| H7 local DAgger separation | local DAgger min min separation ≥4 × collision radius |
| H8 local DAgger over BC | local DAgger task success ≥ local BC +0.40 |
| H9 local DAgger near teacher | local DAgger mean score ≥0.85 × teacher mean score |
| H10 phase ablation valid | phase DAgger task success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H11 replay/hash | exact (local DAgger seed 360150) |
| H12 cost | rows/episodes/rounds/seconds reported |

## Freeze rule

- All gates pass: shared local-view BC/DAgger is a valid learned
  formation-convoy baseline; phase-aware features are reported as a neutral
  control ablation; no benchmark freeze.
- H1/H2 fail: task/baseline invalid; stop.
- H3–H9 fail: learned baseline claim differs; report honestly, do not tune on
  formal seeds.
- H10 fail: phase-aware ablation differs from local baseline; report.
- H11/H12 fail: determinism/reporting issue; fix before interpreting.
- Do not tune features, sensor range, hidden size, max_iter, DAgger budget,
  training seeds, task geometry, or formal seeds on test.

## Do not

- Add benchmark freeze or change frozen `drone-v0.1`.
- Change canonical collision/world defaults or 0224 task contract.
- Retune 0224.
- Mix drone and factory scores.
