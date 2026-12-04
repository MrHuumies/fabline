# Experiment 0174 — BC/DAgger on randomized-target search

- **Status:** complete (positive temporal/partial-observation method result; no
  benchmark freeze)
- **Date:** 2026-12-05
- **Type:** world #2 / temporal partial-observation method
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_random_search_bc.py`
- **CLI:** `python -m fabline drone-random-search-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0070, ADR 0071, experiments 0172–0173

## Result in one paragraph

**Feedforward BC fails on randomized-target search; DAgger recovers the search
policy.** BC reaches only **0.05 success / 0.5406 score / 2398.3 steps** (no
collisions), while two DAgger rounds ×50 recover **1.00 / 10.3918 / 480.5**,
matching the teacher **1.00 / 10.3918 / 483.8**. The target is hidden beyond 30
units. All seven gates pass, including exact replay hash. This is the first
strong BC-vs-DAgger separation in world #2. No benchmark freeze.

## Method

- Task: randomized target y ~ U(20,80), target hidden beyond 30 units.
- Teacher: stateful sweep policy (virtual pass, vertical sweep, target homing).
- Features: 28-feature local observation; no explicit sweep-direction flag.
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 100 teacher episodes (49,238 rows); 2 DAgger rounds ×50 student
  episodes (182,383 rows total); 426.6 s.
- Evaluation: seeds 110150–110169, one episode each.
- Baselines: hover, random, privileged PD, teacher, BC, DAgger.
- Replay: DAgger actions on seed 110150 with the random-target layout reproduce
  the final state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 56.40 |
| random | 0.0047 | 0.00 | 0.85 | 1290.5 | 55.74 |
| PD (privileged) | 0.5805 | 0.05 | 0.95 | 71.8 | 45.01 |
| teacher sweep | 10.3918 | 1.00 | 0.00 | 483.8 | 1.00 |
| BC | 0.5406 | **0.05** | 0.00 | 2398.3 | 50.66 |
| **DAgger (2×50)** | **10.3918** | **1.00** | **0.00** | **480.5** | **0.99** |

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 BC fails | BC ≤0.20 | **pass**, 0.05 |
| H3 DAgger success | DAgger ≥0.90 | **pass**, 1.00 |
| H4 DAgger gain | DAgger ≥ BC +0.50 | **pass**, +0.95 |
| H5 near teacher score | DAgger ≥0.90 × teacher | **pass**, equal |
| H6 replay/hash | exact | **pass** |
| H7 cost | rows/episodes/seconds reported | **pass**, 182,383 rows / 426.6 s |

`positive = true`; no benchmark freeze.

## Interpretation

- **BC fails specifically on the search task, not on basic control.** It barely
  moves from the start and never finds the target.
- **DAgger recovers with a feedforward MLP.** The observation has no explicit
  sweep-direction flag, but position and velocity carry enough signal; this is a
  distribution-shift result, not proof that recurrence is required.
- **This is the strongest DAgger separation in world #2.** It is a method
  result on one fixed randomized layout; it is not a benchmark freeze.
- **The target remains partially observed.** Full success is measured with the
  same beacon and sweep policy used by the teacher.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. A frame-stack comparison — 0175 lifts BC to 0.50 but still needs DAgger for
   1.00.
2. A recurrent comparison to test recurrence beyond a 4-frame stack.
3. A robustness/OOD variant (wind, mass, sensor bias) on the randomized task.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-random-search.md`](../../tasks/drone-random-search.md)
- Raw results: `results/drone-random-search-bc/` (ignored)
