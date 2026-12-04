# Experiment 0166 — Behavior cloning + DAgger on drone waypoint

- **Status:** preregistered
- **Date:** 2026-12-04
- **Type:** world #2 / learned continuous control baseline
- **Task:** `world.drone.waypoint.v1`
- **Code:** `src/fabline/harness/drone_bc.py`
- **CLI:** `python -m fabline drone-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, experiments 0165

## Question

Can behavior cloning from the scripted PD teacher produce a deterministic learned
continuous-control baseline, and does DAgger close the closed-loop drift?

## Pilot (disclosed)

- 100 teacher episodes, MLP 64×64: BC 6.14 / 0.60 / 616.2 steps.
- Two DAgger rounds (50 student episodes each): 10.293 / 1.00 / 375.0 steps.
- PD: 10.31 / 1.00 / 364.6 steps.

The formal block uses 100 teacher episodes, two DAgger rounds, and 20 evaluation
seeds.

## Method

- Teacher: PD (`kp=0.1`, `kd=0.5`).
- Features: 12-feature global observation for one drone.
- Actions: 2D continuous thrust; labels are teacher actions.
- Model: StandardScaler + MLPRegressor (64×64), random_state 0.
- DAgger: 2 rounds ×50 student episodes, labels from PD at visited states.
- Evaluation: seeds 110150–110169, one episode each; max 1,000 steps.
- Baselines: hover, random, PD.
- Replay: record DAgger actions on the first seed and compare final state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | PD success ≥0.60 |
| H2 BC success | BC success ≥0.60 |
| H3 BC gap | DAgger ≥ random +0.50 |
| H4 DAgger success | DAgger success ≥0.80 |
| H5 near PD score | DAgger score ≥0.90 × PD score |
| H6 replay/hash | DAgger replay hash exact |
| H7 cost | rows/episodes/seconds reported |

## Freeze rule

- All gates pass: positive learned baseline; no automatic benchmark freeze.
- H2 fails: BC does not learn; report a negative baseline.
- H4/H5 fail: DAgger does not close the drift; report the gap.
- H6 fails: determinism/replay issue; stop and fix.
- H1/H7 fail: contract/reporting issue.
- Do not tune MLP size, DAgger rounds, seeds, or gains on test.

## Do not

- Freeze a drone benchmark.
- Claim sim-to-real or general continuous control.
- Add obstacles/sensors/multi-agent in this experiment.
- Tune PD or the learner after the formal block.
