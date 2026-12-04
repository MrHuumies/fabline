# Experiment 0175 — Frame-stack BC/DAgger on randomized-target search

- **Status:** preregistered
- **Date:** 2026-12-05
- **Type:** world #2 / temporal partial-observation method
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_random_search_frame_bc.py`
- **CLI:** `python -m fabline drone-random-search-frame-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0071, experiments 0173–0174

## Question

Does an explicit frame stack improve behavior cloning on randomized-target
search, where the feedforward BC baseline failed at 0.05 success?

## Pilot (disclosed)

- 4-frame stack, 100 teacher episodes, 2 DAgger rounds ×50, 64×64 MLP.
- Teacher sweep: **10.3918 / 1.00 / 483.8 steps / 0.00 collisions**.
- Frame-stack BC: **5.1748 / 0.50 / 1081.0 steps / 0.25 collisions**.
- Frame-stack DAgger: **10.3918 / 1.00 / 495.8 steps / 0.00 collisions**.
- Feedforward reference (0174): BC 0.05, DAgger 1.00.
- Training: 134,061 DAgger rows; 369.9 s.
- All six pilot gates pass. The formal block reuses the 20 standard seeds and is
  a deterministic method audit, not a generalization estimate.

## Method

- Task: randomized target y ~ U(20,80), target hidden beyond 30 units.
- Observation: 4-frame stack of the 28-feature local observation (112 features).
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 100 teacher episodes; 2 DAgger rounds ×50 student episodes.
- Baselines: hover, random, privileged PD, teacher, frame-stack BC, frame-stack
  DAgger. The feedforward result is the 0174 reference.
- Replay: frame-stack DAgger actions on seed 110150 with the random-target layout
  reproduce the final state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 frame BC improves | frame BC ≥0.50 |
| H3 frame DAgger success | frame DAgger ≥0.90 |
| H4 near teacher score | frame DAgger ≥0.90 × teacher score |
| H5 replay/hash | exact |
| H6 cost | rows/episodes/seconds reported |

## Freeze rule

- All gates pass: positive evidence that explicit history helps BC; no automatic
  benchmark freeze.
- H1 fails: teacher/task issue; stop.
- H2 fails: frame-stack BC does not improve over the feedforward 0.05 baseline;
  report a negative/mixed result.
- H3/H4 fail: frame-stack DAgger does not recover; report.
- H5 fails: determinism/replay issue; stop and fix.
- H6 fails: reporting issue.
- Do not tune window size, MLP size, DAgger rounds, seeds, target range, beacon,
  or sweep path on test.

## Do not

- Freeze a drone benchmark.
- Claim sim-to-real or general continuous control.
- Claim frame stacking is sufficient: it only reaches 0.50 without DAgger.
- Add new layouts, sensors, or multi-agent coverage in this experiment.
