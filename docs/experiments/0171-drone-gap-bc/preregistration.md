# Experiment 0171 — Limited-data BC/DAgger on the offset-gap task

- **Status:** preregistered
- **Date:** 2026-12-04
- **Type:** world #2 / data-efficiency and imitation baseline
- **Task:** `world.drone.gap-waypoint.v1` (0170)
- **Code:** `src/fabline/harness/drone_gap_bc.py`
- **CLI:** `python -m fabline drone-gap-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0069, experiments 0170

## Question

When demonstrations are scarce, does behavior cloning remain weak while DAgger
recovers the scripted local policy on the offset-gap task?

## Pilot (disclosed)

All budgets used the same 20 evaluation seeds, 64×64 MLP, and two DAgger rounds.

| Teacher episodes | BC success | DAgger success (round 2) |
|---:|---:|---:|
| 3 | 0.25 | 0.75 |
| **5** | **0.60** | **1.00** |
| 10 | 1.00 | 1.00 |
| 20 | 0.50 | 1.00 |

The 5-episode budget is chosen because it leaves a clear BC gap while DAgger
recovers. The 10/20-episode results also show that limited-data BC is unstable,
not monotonic. The formal block reuses the 20 standard seeds and is a
deterministic budget audit, not a generalization estimate.

## Method

- Task: offset-gap wall (0170); 20 seeds 110150–110169; max 2,500 steps.
- Teacher: 16-ray local potential (`kp=0.1`, `kd=0.5`, `repulsion=1.0`).
- Features: 28-feature local observation.
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 5 teacher episodes; 2 DAgger rounds ×5 student episodes.
- Baselines: hover, random, target-only PD, local teacher, BC, DAgger.
- Replay: DAgger actions on seed 110150 with the gap layout reproduce the final
  state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 BC limited | 0.20 ≤ BC success ≤0.80 |
| H3 DAgger success | DAgger ≥0.90 |
| H4 DAgger gain | DAgger ≥ BC +0.20 |
| H5 near teacher score | DAgger ≥0.90 × teacher score |
| H6 replay/hash | exact |
| H7 cost | rows/episodes/seconds reported |

## Freeze rule

- All gates pass: positive data-efficiency result; no automatic benchmark freeze.
- H1 fails: teacher/task issue; stop.
- H2 fails because BC is below 0.20: budget too small; report.
- H2 fails because BC is above 0.80: BC saturated; the budget is not limited
  enough; report, do not lower the budget to force a win.
- H3/H4 fail: DAgger does not recover; report a negative result.
- H5 fails: DAgger is successful but far below teacher score; report.
- H6 fails: determinism/replay issue; stop and fix.
- H7 fails: reporting issue.
- Do not tune MLP size, DAgger rounds, evaluation seeds, or task layout on test.

## Do not

- Freeze a drone benchmark.
- Claim sim-to-real or general continuous control.
- Add new layouts, sensors, or multi-agent coverage in this experiment.
- Hide the instability of limited-data BC.
