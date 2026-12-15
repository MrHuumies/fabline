# Experiment 0208 — Learned separation baseline on crossing-swap

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / learned separation BC/DAgger baseline
- **Task:** `world.drone.crossing-swap.v1`
- **Code:** `src/fabline/harness/drone_crossing_swap_bc.py`
- **CLI:** `python -m fabline drone-crossing-swap-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085, ADR 0086, experiment 0207

## Question

Can a centralized learned policy clone the separation-aware scripted policy on
the crossing-swap task, and does DAgger recover the separation behavior that
naive BC misses? Does the learned policy reach task success and minimum
separation close to the scripted teacher?

## Pilot (disclosed)

Seeds 110150–110169; teacher separation-aware policy from 0207 (task success
1.00, violations 0.00, min separation 9.94, steps 291.3, score 10.4491).
Training: 20 teacher episodes seeds 31000–31019; DAgger rounds 2 × 20
episodes (seeds 32000 and 33000 blocks); observation `world.observe()` (20
features); action 4D (2 drones × 2); MLPRegressor hidden=(64, 64),
max_iter=300, random_state=0.

| Policy | Task success | Violations | Min min sep | Steps | Score |
|---|---:|---:|---:|---:|---:|
| independent PD | 0.00 | 1.00 | 0.005 | 239.3 | 10.4492 |
| separation-aware teacher | 1.00 | 0.00 | 9.94 | 291.3 | 10.4491 |
| BC | 0.10 | 0.55 | 0.013 | 1382.9 | 1.0042 |
| DAgger round 1 | 0.25 | 0.00 | 8.37 | 1204.2 | 2.8416 |
| DAgger round 2 | 0.95 | 0.00 | 9.90 | 368.8 | 9.9476 |

Pilot BC rows 5,852; DAgger round 1 32,230; round 2 52,821; ~41 s. BC is weak
and violates separation in over half of episodes; DAgger round 2 reaches near
teacher task success and separation.

## Method

- Task contract is `world.drone.crossing-swap.v1`: two drones swap positions
  on a seeded lane, task-layer `separation_min=8.0`; task success = world
  success and no violation.
- Teacher: separation-aware PD from 0207 (`kp=0.2`, `kd=0.5`, avoid radius 60,
  repulsion 1.0, side gain 3.0); independent PD, hover, and random baselines
  reported alongside.
- BC: 20 teacher episodes seeds 31000–31019; observation `world.observe()` 20
  features; 4D action flattened; `StandardScaler` + `MLPRegressor(hidden=(64,
  64), max_iter=300, random_state=0)`.
- DAgger: 2 rounds × 20 episodes, β=1 student rollouts (student actions,
  teacher labels) on seeds 32000–32019 and 33000–33019; retrain on all rows.
- Evaluate `bc`, `dagger` (final round), teacher, independent, hover, random
  on 20 seeds; record task success, world success, violation rate, min min
  separation, steps, score.
- Replay: final DAgger policy on seed 110150; deterministic replay must match
  the state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | task success ≥0.80 and violations ≤0.05 |
| H2 BC fails separation | BC task success ≤0.40 and violation rate ≥0.30 |
| H3 DAgger task success | ≥0.80 |
| H4 DAgger violation rate | ≤0.05 |
| H5 DAgger min separation | min min sep ≥8.0 |
| H6 DAgger near teacher score | mean score ≥ 0.90 × teacher score |
| H7 DAgger over BC | task success ≥ BC +0.50 |
| H8 replay/hash | exact |
| H9 cost | rows/seconds/episodes reported |

## Freeze rule

- All gates pass: positive learned separation baseline; no benchmark freeze.
- H1 fail: teacher changed; stop.
- H3–H7 fail: copy whether BC/DAgger is insufficient; report negative/mixed and
  do not tune on test.
- H8–H9 fail: determinism/reporting issue; fix before interpreting.
- Do not tune teacher gains, avoid radius, separation_min, observation
  features, hidden size, epochs, episode budgets, seeds, or task on test.

## Do not

- Add canonical collision/damage physics or a benchmark freeze.
- Tune the teacher or model on test.
- Add a new task variant in this experiment.
- Mix drone and factory scores.
