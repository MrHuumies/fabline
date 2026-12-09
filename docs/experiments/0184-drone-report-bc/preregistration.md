# Experiment 0184 — Learned receiver for the one-shot report

- **Status:** preregistered
- **Date:** 2026-12-09
- **Type:** world #2 / learned communication receiver
- **Task:** `world.drone.scout-report.v1` (0183)
- **Code:** `src/fabline/harness/drone_report_bc.py`
- **CLI:** `python -m fabline drone-report-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0075, experiment 0183

## Question

Can a blind follower learn to use the one-shot target-position report to home,
while the scout and report channel stay scripted?

## Pilot (disclosed)

- 100 teacher episodes, 2 DAgger rounds ×50, 64×64 MLP.
- Teacher (scripted scout + scripted blind): **10.3700 / 1.00 / 448.6 steps**.
- Learned receiver BC: **10.3699 / 1.00 / 447.5 steps**.
- Learned receiver DAgger: **10.3700 / 1.00 / 449.1 steps**.
- Training: 45,263 teacher rows; 90,363 DAgger rows; 250.8 s.
- The receiver BC already saturates; DAgger adds no gain. The formal block
  reuses the 20 standard seeds and is a deterministic baseline audit, not a
  generalization estimate.

## Method

- Task: 2 drones, one shared target, one report, scout scripted.
- Blind observation: 28 features (own 8 + 16 rays + role/report flags + report
  offset).
- Action: 2D continuous thrust for the blind follower; scout action is scripted.
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 100 teacher episodes; 2 DAgger rounds ×50 student episodes.
- Baselines: scripted teacher, receiver BC, receiver DAgger.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: learned receiver actions + report metadata reproduce the joint state
  hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 BC success | receiver BC ≥0.60 |
| H3 DAgger success | receiver DAgger ≥0.80 |
| H4 near teacher score | DAgger ≥0.90 × teacher |
| H5 replay/hash | exact |
| H6 cost | rows/episodes/seconds reported |

## Freeze rule

- All gates pass: positive learned-receiver baseline; no automatic benchmark
  freeze.
- H1 fails: task/teacher issue; stop.
- H2 fails: BC does not learn to use the report; report.
- H3/H4 fail: DAgger does not recover; report.
- H5 fails: determinism/replay issue; stop and fix.
- H6 fails: reporting issue.
- If BC saturates, report saturation; do not add difficulty or tune on test.
- Do not tune MLP size, DAgger rounds, seeds, report range, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim emergent language or learned report generation.
- Add delay/noise/bandwidth or a learned reporter in this experiment.
- Hide the saturation.
