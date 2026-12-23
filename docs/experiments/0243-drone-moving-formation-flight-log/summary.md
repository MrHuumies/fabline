# Experiment 0243 — Offline recovery-flight-log control for moving formation

- **Status:** complete (**positive**: all 10 gates pass; recovery-log BC reaches
  1.00 task/world success / 0 collisions / 0 formation+corridor violations
  with no online student queries, while clean-log BC is 0.00 and row-matched
  clean-log BC is 0.35; no retuning; no benchmark freeze; frozen `drone-v0.1`
  untouched)
- **Date:** 2026-12-23
- **Type:** world #2 / offline flight-log control with recovery coverage
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_flight_log.py`
- **CLI:** `python -m fabline drone-moving-formation-flight-log`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0115, ADR 0116,
  ADR 0118, ADR 0124, ADR 0125, ADR 0126, ADR 0127, experiments 0231–0242

## Result in one paragraph

**A purely offline recovery flight log — clean expert teacher labels on state
trajectories reached under seeded action perturbations — matches teacher
moving-formation control without any online student queries, while clean
teacher logs fail and row-matched clean logs remain weak.** On fresh seeds
730150–730169, recovery-log BC (30 episodes cycling perturbation levels
`{0.0,0.5,1.0,1.5}`, 63,736 rows) reaches **1.00 task/world success / 0
collisions / 0 formation+corridor violations / min sep 9.45 / peak formation
radius 10.52 / 406.6 steps / score 10.2619**, matching the teacher (1.00 / 0 /
0 / 0 / min sep 10.09 / peak 9.82 / 375.0 steps / 10.2618). Clean 30-episode
teacher-log BC reaches **0.00 success** (0.85 collisions, 1.00 formation and
corridor violations, min sep 0.03, peak 74.78, score 0.0421); row-matched clean
BC (43 episodes, 64,472 rows) reaches only **0.35 success** (0.65 collisions,
0.65 formation/corridor violations, min sep 0.01, peak 69.25, score 3.6389).
Independent PD is 0.00 / collisions 1.00 / violations 0.35. Row counts:
44,984 clean / 64,472 row-matched clean / 63,736 recovery (all offline,
`student_queries = 0`). Replay exact (recovery BC seed 730150, 381 actions,
hash `81d169bc30d428f8b186b54933f3bbabdc4dbda4df8c3130e473a84870785468`);
all 10 gates pass; `positive = true`; no retuning; frozen `drone-v0.1`
untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `720150–720169`; formal seeds `730150–730169` were not
inspected before pre-registration. Task contract unchanged from 0231/0232;
17-feature local view, sensor range 60, shared 64×64 MLP max_iter 300,
training seed start 31000. Offline log collection logs teacher actions as
labels and executes teacher + seeded Gaussian action noise `N(0, level)`
clipped to `[-1,1]` (level 0 = clean), with per-episode RNG `(seed, 0x0FF1)`;
no student queries.

| Policy | Task succ | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak rad | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.00 | 0.00 | 1.00 | 0.40 | 0.40 | 0.00 | 0.35 | 11.36 | 100.8 | 0.0826 |
| teacher | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 9.96 | 10.02 | 374.8 | 10.2614 |
| clean_log_bc | 0.00 | 0.00 | 0.85 | 1.00 | 1.00 | 1.00 | 0.00 | 73.79 | 1444.8 | 0.0691 |
| clean_matched_bc | 0.35 | 0.35 | 0.55 | 0.65 | 0.65 | 0.65 | 0.00 | 65.89 | 1074.2 | 3.6270 |
| recovery_log_bc | **1.00** | **1.00** | **0.00** | **0.00** | **0.00** | **0.00** | 9.70 | 10.93 | 423.9 | 10.2616 |

Pilot rows: clean 44,984 / matched 64,472 / recovery 63,736; 82.6 s. Pilot
summary: recovery-minus-clean +1.00, recovery-minus-matched +0.65. Pilot
replay recovery BC seed 720150: 536 actions, exact hash
`2d0645a4ad11b39c8aba624a10efe986cea2000d698443093b08a05ebe684fc4`.
All 10 pilot gates pass; formal design/gates unchanged and formal seeds fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232 (target
  velocity `(0.6,0)`, formation radius ≤11, corridor band ±20, canonical
  collision radius 1.0).
- Offline recovery flight log: at each tick record 17-feature
  `local_observation` and clean teacher action labels; execute teacher action
  plus seeded Gaussian action noise at cycling perturbation levels
  `{0.0,0.5,1.0,1.5}` clipped to `[-1,1]`; no online student queries
  (`student_queries=0`).
- Conditions: clean log BC 30 episodes (seeds 31000–31029); row-matched clean
  BC 43 episodes (seeds 31000–31042); recovery log BC 30 episodes cycling
  perturbation levels (seeds 31000–31029).
- Shared 64×64 MLP (StandardScaler, max_iter 300, random_state 0), sensor
  range 60.
- Evaluate independent PD, moving teacher, clean-log BC, row-matched clean BC,
  recovery-log BC on fresh seeds 730150–730169; replay recovery BC seed 730150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 730150–730169)

Rows: clean 44,984 / row-matched clean 64,472 / recovery 63,736; 20 seeds;
84.3 s. Replay exact: recovery BC seed 730150, 381 actions, hash
`81d169bc30d428f8b186b54933f3bbabdc4dbda4df8c3130e473a84870785468`.

| Policy | Task succ | World succ | Coll | Viol | Form viol | Corr viol | Min sep | Peak rad | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| independent | 0.00 | 0.00 | 1.00 | 0.35 | 0.35 | 0.00 | 0.33 | 11.36 | 97.0 | 0.0800 |
| teacher | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 10.09 | 9.82 | 375.0 | 10.2618 |
| clean_log_bc | 0.00 | 0.00 | 0.85 | 1.00 | 1.00 | 1.00 | 0.03 | 74.78 | 1488.3 | 0.0421 |
| clean_matched_bc | 0.35 | 0.35 | 0.65 | 0.65 | 0.65 | 0.65 | 0.01 | 69.25 | 1075.5 | 3.6389 |
| recovery_log_bc | **1.00** | **1.00** | **0.00** | **0.00** | **0.00** | **0.00** | 9.45 | 10.52 | 406.6 | 10.2619 |

- Teacher min sep 10.088 / peak 9.821; independent collisions 1.00 / min sep
  0.334 / peak 11.364.
- Clean log BC: success 0.00, collisions 0.85, formation/corridor violations
  1.00/1.00, min sep 0.032, peak 74.782, score 0.0421.
- Row-matched clean BC: success 0.35, collisions 0.65, formation/corridor
  violations 0.65/0.65, min sep 0.006, peak 69.255, score 3.6389.
- Recovery log BC: success/world 1.00, collisions 0.00, formation/corridor
  violations 0.00/0.00, min sep 9.453, peak 10.520, steps 406.6, score
  10.2619 (teacher 10.2618).
- Summary: recovery-minus-clean +1.00, recovery-minus-matched +0.65.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 10.09 |
| H2 independent fails | task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 clean log BC weak | clean 30-episode BC task success ≤0.20 | pass, 0.00 |
| H4 recovery over row-matched clean | recovery ≥ row-matched clean +0.40 | pass, 1.00 vs 0.35 (+0.65) |
| H5 recovery success and constraints | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 |
| H6 recovery separation margin | min sep ≥4 × collision radius | pass, 9.45 |
| H7 recovery over clean | recovery ≥ clean +0.40 | pass, 1.00 vs 0.00 (+1.00) |
| H8 recovery near teacher score | score ≥0.85 × teacher | pass, 10.2619 vs 10.2618 |
| H9 replay/hash | exact (recovery BC seed 730150) | pass |
| H10 cost | rows/episodes/perturbation levels/seconds reported | pass |

`positive = true`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Offline recovery logs close the BC gap without online queries.** Recovery
  BC matches teacher success/constraints/score with zero student queries,
  whereas clean teacher-log BC fails completely and row-matched clean logs
  only reach 0.35. Recovery-state coverage, not row count, is the driver.
- **The perturbation curriculum matters.** Cycling levels `{0,0.5,1.0,1.5}`
  over 30 episodes exposes the teacher to off-trajectory states and records
  corrective teacher labels; 30 episodes (~63.7k rows) are enough.
- **Clean logs and row-matched clean logs remain unsafe.** Clean 30 BC has
  0.85 collisions / 1.00 violations; matched 43 BC has 0.65 collisions / 0.65
  violations. More clean logs alone do not solve covariate shift.
- **Pilot vs formal.** Pilot recovery 1.00 vs clean 0.00 vs matched 0.35;
  formal recovery 1.00 vs clean 0.00 vs matched 0.35. Conclusion unchanged.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report positive offline recovery-flight-log result; do not retune 0243 or
   0231–0242.
2. Recovery-log robustness/variants (noise, delay, wind, held-out velocities),
   different log perturbations, or behavioral-cloning algorithm comparisons
   require fresh pre-registrations.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- RFCs: [`../../rfcs/0048-drone-moving-targets.md`](../../rfcs/0048-drone-moving-targets.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- ADR: [`../../decisions/0127-drone-moving-formation-flight-log.md`](../../decisions/0127-drone-moving-formation-flight-log.md)
- Raw results: `results/drone-moving-formation-flight-log/` (ignored)
