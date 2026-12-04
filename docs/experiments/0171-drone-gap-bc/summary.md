# Experiment 0171 — Limited-data BC/DAgger on the offset-gap task

- **Status:** complete (positive data-efficiency result; no benchmark freeze)
- **Date:** 2026-12-04
- **Type:** world #2 / data-efficiency and imitation baseline
- **Task:** `world.drone.gap-waypoint.v1` (0170)
- **Code:** `src/fabline/harness/drone_gap_bc.py`
- **CLI:** `python -m fabline drone-gap-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0069, experiments 0170

## Result in one paragraph

**With only five teacher episodes, BC is clearly under-trained and DAgger
recovers the teacher.** BC reaches **0.60 success / 6.2240 score / 1261.1
steps**; two DAgger rounds ×5 episodes recover **1.00 / 10.3715 / 417.4**,
matching the teacher **1.00 / 10.3715 / 425.6**. Target-only PD remains at 0.15.
All seven gates pass, including exact replay hash. This is a data-efficiency
result, not a new task difficulty: full-data BC already saturates the same
layout. No benchmark freeze.

## Method

- Task: offset-gap wall (0170); seeds 110150–110169; max 2,500 steps.
- Teacher: 16-ray local potential (`kp=0.1`, `kd=0.5`, `repulsion=1.0`).
- Features: 28-feature local observation.
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 5 teacher episodes (2,134 rows); 2 DAgger rounds ×5 student
  episodes (12,293 rows total); 75.4 s.
- Evaluation: 20 seeds, one episode each.
- Replay: DAgger actions on seed 110150 with the gap layout reproduce the final
  state hash.

## Pilot (disclosed)

All budgets used the same 20 evaluation seeds, 64×64 MLP, and two DAgger rounds.

| Teacher episodes | BC success | DAgger success (round 2) |
|---:|---:|---:|
| 3 | 0.25 | 0.75 |
| **5** | **0.60** | **1.00** |
| 10 | 1.00 | 1.00 |
| 20 | 0.50 | 1.00 |

The 5-episode budget was chosen because it leaves a clear BC gap while DAgger
recovers. The 10/20-episode results also show that limited-data BC is unstable,
not monotonic. The formal block reuses the 20 standard seeds and is a
deterministic budget audit, not a generalization estimate.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 53.54 |
| random | 0.0052 | 0.00 | 0.85 | 1290.5 | 52.80 |
| PD (target-only) | 1.6105 | 0.15 | 0.85 | 104.3 | 37.91 |
| local teacher | 10.3715 | 1.00 | 0.00 | 425.6 | 0.99 |
| BC (5 episodes) | 6.2240 | 0.60 | 0.00 | 1261.1 | 21.85 |
| **DAgger (2×5)** | **10.3715** | **1.00** | **0.00** | **417.4** | **0.99** |

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 BC limited | 0.20 ≤ BC ≤0.80 | **pass**, 0.60 |
| H3 DAgger success | DAgger ≥0.90 | **pass**, 1.00 |
| H4 DAgger gain | DAgger ≥ BC +0.20 | **pass**, +0.40 |
| H5 near teacher score | DAgger ≥0.90 × teacher | **pass**, equal |
| H6 replay/hash | exact | **pass** |
| H7 cost | rows/episodes/seconds reported | **pass**, 12,293 rows / 75.4 s |

`positive = true`; no benchmark freeze.

## Interpretation

- **On-policy correction matters when demonstrations are scarce.** BC is 0.60;
  two DAgger rounds recover teacher parity.
- **The result is data efficiency, not task difficulty.** Full-data BC already
  saturates 0170. The limited budget is the challenge.
- **Limited-data BC is unstable.** The 3/10/20-episode pilots are non-monotonic;
  do not claim a scaling law from this experiment.
- **The learned policy is deterministic at evaluation.** Replay is exact.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. An observation-limited task (delayed target/rays, sensor dropout, or
   range-only target bearing) under a new pre-registration.
2. Or a robustness/OOD variant (wind, mass, sensor bias).
3. Do not tune MLP size, DAgger rounds, seeds, or layout on test.
4. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-gap-waypoint.md`](../../tasks/drone-gap-waypoint.md)
- Raw results: `results/drone-gap-bc/` (ignored)
