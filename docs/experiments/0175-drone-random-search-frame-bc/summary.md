# Experiment 0175 — Frame-stack BC/DAgger on randomized-target search

- **Status:** complete (positive temporal/partial-observation method result; no
  benchmark freeze)
- **Date:** 2026-12-05
- **Type:** world #2 / temporal partial-observation method
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_random_search_frame_bc.py`
- **CLI:** `python -m fabline drone-random-search-frame-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0071, experiments 0173–0174

## Result in one paragraph

**Explicit history helps BC, but not enough to replace DAgger.** A 4-frame stack
raises BC from the feedforward 0.05 baseline to **0.50 success / 5.1748 score /
1081.0 steps**, though it still collides on 0.25 of seeds. Frame-stack DAgger
recovers **1.00 / 10.3918 / 495.8** with zero collisions, matching the teacher
**1.00 / 10.3918 / 483.8**. All six gates pass, including exact replay hash.
The result is positive evidence for history, but the task remains a fixed
randomized layout with no benchmark freeze.

## Method

- Task: randomized target y ~ U(20,80), hidden beyond 30 units.
- Observation: 4-frame stack of the 28-feature local observation (112 features).
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 100 teacher episodes (49,238 rows); 2 DAgger rounds ×50 student
  episodes (134,061 rows total); 258.1 s.
- Evaluation: seeds 110150–110169, one episode each.
- Baselines: hover, random, privileged PD, teacher sweep, frame-stack BC,
  frame-stack DAgger.
- Feedforward reference from 0174: BC 0.05, DAgger 1.00.
- Replay: frame-stack DAgger actions on seed 110150 with the random-target
  layout reproduce the final state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 56.40 |
| random | 0.0047 | 0.00 | 0.85 | 1290.5 | 55.74 |
| PD (privileged) | 0.5805 | 0.05 | 0.95 | 71.8 | 45.01 |
| teacher sweep | 10.3918 | 1.00 | 0.00 | 483.8 | 1.00 |
| frame-stack BC | 5.1748 | **0.50** | 0.25 | 1081.0 | 31.68 |
| **frame-stack DAgger (2×50)** | **10.3918** | **1.00** | **0.00** | **495.8** | **1.00** |

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 frame BC improves | frame BC ≥0.50 | **pass**, 0.50 |
| H3 frame DAgger success | frame DAgger ≥0.90 | **pass**, 1.00 |
| H4 near teacher score | frame DAgger ≥0.90 × teacher | **pass**, equal |
| H5 replay/hash | exact | **pass** |
| H6 cost | rows/episodes/seconds reported | **pass**, 134,061 rows / 258.1 s |

`positive = true`; no benchmark freeze.

## Interpretation

- **History helps.** The frame stack lifts BC from 0.05 to 0.50 on the same task
  and seeds.
- **History alone is not enough.** Frame-stack BC still collides on 0.25 of seeds
  and reaches only half the teacher score.
- **DAgger remains the stronger correction.** Frame-stack DAgger reaches teacher
  parity with zero collisions.
- **This is one fixed distribution.** The result does not establish a general
  memory requirement or a recurrence advantage; a recurrent policy is still a
  separate comparison.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. A fixed-window GRU comparison — 0176 reaches 0.70 BC with 20 teacher episodes.
2. A true online recurrent policy or robustness/OOD variant next.
3. Do not tune window size, MLP size, DAgger rounds, seeds, or layout on test.
4. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-random-search.md`](../../tasks/drone-random-search.md)
- Raw results: `results/drone-random-search-frame-bc/` (ignored)
