# Experiment 0169 — BC/DAgger on the blocked-waypoint drone task

- **Status:** preregistered
- **Date:** 2026-12-04
- **Type:** world #2 / learned continuous-control baseline
- **Task:** `world.drone.blocked-waypoint.v1`
- **Code:** `src/fabline/harness/drone_block_bc.py`
- **CLI:** `python -m fabline drone-block-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, ADR 0068, experiments 0168

## Question

Can behavior cloning from the local 16-ray potential teacher produce a
deterministic learned local controller on the blocked layout, and does DAgger
change it?

## Pilot (disclosed)

- 100 teacher episodes, 64×64 MLP, 2 DAgger rounds ×50 episodes.
- BC: **10.4665 / 1.00 / 526.2 steps / 0.00 collisions**.
- DAgger: **10.4665 / 1.00 / 546.1 steps / 0.00 collisions**.
- Teacher local potential: **10.4665 / 1.00 / 539.6 steps**; target-only PD:
  0.7047 / 0.05.
- BC already saturates the task in the pilot; DAgger is a control, not a
  necessary improvement. The formal block reuses the 20 standard seeds and is a
  deterministic task audit, not a generalization estimate.

## Method

- Task: one drone, 100×100, one obstacle at (50, 50), radius 10, max 2,000
  steps; seeds 110150–110169.
- Teacher: 16-ray local potential (`kp=0.1`, `kd=0.5`, `repulsion=4.0`).
- Features: 28-feature local observation (12 global + 16 normalized rays).
- Actions: 2D continuous thrust; labels are teacher actions.
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 100 teacher episodes; 2 DAgger rounds ×50 student episodes.
- Evaluation: 20 seeds, one episode each.
- Baselines: hover, random, target-only PD, local teacher, BC, DAgger.
- Replay: DAgger actions on seed 110150 with the block layout reproduce the
  final state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | local teacher ≥0.80 |
| H2 BC success | BC ≥0.80 |
| H3 blind gap | DAgger ≥ PD +0.50 |
| H4 DAgger success | DAgger ≥0.90 |
| H5 near teacher score | DAgger ≥0.90 × teacher score |
| H6 replay/hash | exact |
| H7 cost | rows/episodes/seconds reported |

## Freeze rule

- All gates pass: positive learned local baseline; no automatic benchmark
  freeze.
- H2 fails: BC does not learn; report a negative baseline.
- H4/H5 fail: DAgger does not match the teacher; report the gap.
- H6 fails: determinism/replay issue; stop and fix.
- H1/H7 fail: contract/reporting issue.
- If BC already saturates, report that explicitly; do not add difficulty or
  tune the layout in this experiment.
- Do not tune MLP size, DAgger rounds, seeds, gains, or layout on test.

## Do not

- Freeze a drone benchmark.
- Claim sim-to-real or general continuous control.
- Add new layouts, sensors, or multi-agent coverage in this experiment.
- Tune the task to make the learner look better or worse.
