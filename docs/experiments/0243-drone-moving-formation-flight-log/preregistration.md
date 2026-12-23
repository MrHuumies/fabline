# Experiment 0243 — Offline recovery-flight-log control for moving formation

- **Status:** preregistered
- **Date:** 2026-12-23
- **Type:** world #2 / offline flight-log control with recovery coverage
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_flight_log.py`
- **CLI:** `python -m fabline drone-moving-formation-flight-log`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0115, ADR 0116,
  ADR 0118, ADR 0124, ADR 0125, ADR 0126, experiments 0231–0242

## Question

Can a policy trained **purely offline** from a recovery flight log — clean
expert teacher labels recorded on state trajectories reached under seeded
action perturbations — recover moving-formation control where clean teacher-log
BC fails, without any online DAgger student queries? Is the gain explained by
recovery-state coverage rather than merely more logged rows?

## Pilot (disclosed)

Pilot validation seeds `720150–720169`; formal seeds `730150–730169` were not
inspected before pre-registration. Task contract unchanged from 0231/0232:
moving formation, target velocity `(0.6,0)`, formation radius ≤11, corridor
band ±20, canonical collision radius 1.0, 17-feature local view, sensor range
60, shared 64×64 MLP max_iter 300, training seed start 31000.

Offline log collection (no student queries): at each tick the teacher action
is logged as the label; the executed action is the teacher action plus seeded
Gaussian action noise `N(0, level)` clipped to `[-1,1]` (or clean teacher action
at level 0), with per-episode RNG `(seed, 0x0FF1)`. Three conditions:

- `clean_log_bc`: 30 clean teacher episodes (seeds 31000–31029; 44,984 rows).
- `clean_matched_bc`: 43 clean teacher episodes (seeds 31000–31042; 64,472
  rows) to approximately row-match the recovery log.
- `recovery_log_bc`: 30 recovery episodes cycling perturbation levels
  `{0.0, 0.5, 1.0, 1.5}` (seeds 31000–31029; 63,736 rows).

Pilot 82.6 s:

| Policy | Task succ | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak rad | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.00 | 0.00 | 1.00 | 0.40 | 0.40 | 0.00 | 0.35 | 11.36 | 100.8 | 0.0826 |
| teacher | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.96 | 10.02 | 374.8 | 10.2614 |
| clean_log_bc | 0.00 | 0.00 | 0.85 | 1.00 | 1.00 | 1.00 | 0.00 | 73.79 | 1444.8 | 0.0691 |
| clean_matched_bc | 0.35 | 0.35 | 0.55 | 0.65 | 0.65 | 0.65 | 0.00 | 65.89 | 1074.2 | 3.6270 |
| recovery_log_bc | **1.00** | **1.00** | **0.00** | **0.00** | **0.00** | **0.00** | 9.70 | 10.93 | 423.9 | 10.2616 |

Pilot summary: clean-log BC 0.00, row-matched clean BC 0.35, recovery-log BC
1.00; recovery-minus-clean +1.00, recovery-minus-matched +0.65. Pilot replay
recovery BC seed 720150: 536 actions, exact hash
`2d0645a4ad11b39c8aba624a10efe986cea2000d698443093b08a05ebe684fc4`.
All 10 pilot gates pass. Formal design/gates unchanged and formal seeds fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232.
- Offline recovery flight log: clean teacher actions are labels; executed
  actions add deterministic seeded Gaussian noise at cycling levels
  `{0.0,0.5,1.0,1.5}` clipped to `[-1,1]`; no online student queries during
  log collection (`student_queries=0`).
- Conditions:
  - Clean log BC: 30 episodes, noise 0, seeds 31000–31029.
  - Row-matched clean BC: 43 episodes, noise 0, seeds 31000–31042
    (approximately matched to recovery log row count on pilot).
  - Recovery log BC: 30 episodes cycling perturbation levels, seeds
    31000–31029.
- Shared 17-feature `local_observation`, sensor range 60, shared 64×64 MLP
  (StandardScaler, max_iter 300, random_state 0).
- Evaluate independent PD, moving teacher, clean-log BC, row-matched clean BC,
  recovery-log BC on fresh seeds 730150–730169; replay recovery-log BC seed
  730150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | teacher task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails | independent task ≤0.20, collisions ≥0.80 |
| H3 clean log BC weak | clean 30-episode BC task success ≤0.20 |
| H4 recovery over row-matched clean | recovery BC success ≥ row-matched clean BC +0.40 |
| H5 recovery success and constraints | recovery BC task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H6 recovery separation margin | recovery BC min sep ≥4 × collision radius |
| H7 recovery over clean | recovery BC success ≥ clean 30-episode BC +0.40 |
| H8 recovery near teacher score | recovery BC mean score ≥0.85 × teacher mean score |
| H9 replay/hash | exact (recovery BC seed 730150) |
| H10 cost | rows/episodes/perturbation levels/seconds reported |

## Freeze rule

- All gates pass: offline recovery flight logs enable moving-formation control
  where clean logs fail; report positive; no benchmark freeze.
- H1/H2 fail: task/baseline invalid; report.
- H3/H4/H5/H6/H7/H8 fail: report mixed/negative honestly; do not tune
  perturbations, episodes, seeds, rows, or gates on formal seeds.
- H9/H10 fail: determinism/reporting issue; fix before interpreting.
- Do not retune 0231–0242; do not tune on formal seeds.

## Do not

- Change canonical state/physics/collision/replay or frozen `drone-v0.1`.
- Add hidden state, new features, or new mechanics.
- Freeze a benchmark or mix drone/factory scores.
