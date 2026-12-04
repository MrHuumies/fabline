# Experiment 0169 — BC/DAgger on the blocked-waypoint drone task

- **Status:** complete (positive learned baseline, but **saturated**; no benchmark
  freeze)
- **Date:** 2026-12-04
- **Type:** world #2 / learned continuous-control baseline
- **Task:** `world.drone.blocked-waypoint.v1`
- **Code:** `src/fabline/harness/drone_block_bc.py`
- **CLI:** `python -m fabline drone-block-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, ADR 0068, experiments 0168

## Result in one paragraph

**BC from the local potential teacher already saturates the blocked-waypoint
task; DAgger adds no measurable gain.** BC reaches **1.00 success / 10.4665
score / 526.2 steps with zero collisions**, matching the teacher's **1.00 /
10.4665 / 539.6**; two DAgger rounds also reach **1.00 / 10.4665 / 546.1**.
Target-only PD remains at **0.05 success**. All seven gates pass, including
exact replay hash. This is a positive learned baseline, but not a challenge:
the single fixed obstacle is easy to imitate. There is no benchmark freeze.

## Method

- Task: 1 drone; 100×100; one obstacle at (50, 50), radius 10; max 2,000 steps.
- Teacher: 16-ray local potential (`kp=0.1`, `kd=0.5`, `repulsion=4.0`).
- Features: 28-feature local observation (12 global + 16 normalized rays).
- Actions: 2D continuous thrust; labels are teacher actions.
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 100 teacher episodes (52,698 rows); 2 DAgger rounds ×50 student
  episodes (109,656 rows total); 68.5 s.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: DAgger actions on seed 110150 with the block layout reproduce the
  final state hash.

## Pilot (disclosed)

The pilot used the same 100/2×50 budget and gave BC 1.00 / 10.4665, DAgger
1.00 / 10.4665, teacher 1.00 / 10.4665, and PD 0.05. The formal block reproduced
the saturation. It reuses the 20 standard seeds and is a deterministic task
audit, not a generalization estimate.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2000.0 | 66.96 |
| random | 0.0466 | 0.00 | 0.05 | 1989.2 | 60.37 |
| PD (target-only) | 0.7047 | 0.05 | 0.95 | 125.5 | 38.01 |
| local teacher | 10.4665 | 1.00 | 0.00 | 539.6 | 0.99 |
| BC | **10.4665** | **1.00** | **0.00** | 526.2 | 0.99 |
| DAgger | **10.4665** | **1.00** | **0.00** | 546.1 | 0.99 |

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 BC success | BC ≥0.80 | **pass**, 1.00 |
| H3 blind gap | DAgger ≥ PD +0.50 | **pass**, +0.95 |
| H4 DAgger success | DAgger ≥0.90 | **pass**, 1.00 |
| H5 near teacher score | DAgger ≥0.90 × teacher | **pass**, equal |
| H6 replay/hash | exact | **pass** |
| H7 cost | rows/episodes/seconds reported | **pass**, 109,656 rows / 68.5 s |

`positive = true`; no benchmark freeze.

## Interpretation

- **The local potential teacher is learnable.** A 64×64 MLP reaches teacher
  parity from 100 episodes.
- **BC is already enough.** DAgger is a control; it does not improve success,
  score, or collisions on this layout.
- **The task is saturated for this method.** One fixed obstacle is not a
  challenge; the next difficulty must come from layout or observation limits,
  not more DAgger.
- **The learned policy is deterministic at evaluation.** Replay is exact.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. Add a harder layout (wall with a gap, offset obstacle, or multi-obstacle
   course) under a new pre-registration.
2. A limited-data or noisy-sensor variant can test robustness, but only after
   the layout is harder.
3. Do not tune MLP size, DAgger rounds, seeds, gains, or layout on test.
4. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-blocked-waypoint.md`](../../tasks/drone-blocked-waypoint.md)
- Raw results: `results/drone-block-bc/` (ignored)
