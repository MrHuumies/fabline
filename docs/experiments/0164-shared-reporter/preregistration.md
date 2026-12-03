# Experiment 0164 — Centralized joint-report critic

- **Status:** preregistered
- **Date:** 2026-12-03
- **Type:** multi-agent / learned reporter
- **Task:** `factory.power.crew-shared-report.v1` (Phase 2c diagnostic)
- **Code:** `src/fabline/harness/crew_shared_reporter.py`
- **CLI:** `python -m fabline crew-shared-reporter`
- **Benchmark:** no change; `factory-v0.6` remains frozen; Phase 2c is not frozen
- **Related:** experiments 0163 (report audit), 0164

## Question

Can a centralized rollout critic over the whole three-crew report tuple beat the
fixed report-greedy rule and approach union-local assignment?

## Pilot (disclosed)

- 60 sampled report-greedy states, joint report tuples; 3,780 rows.
- Joint critic 32.0 / 0.52.
- Independent per-crew reporter 24.8 / 0.36.
- Report greedy 53.6 / 0.68; report assigned 45.6 / 0.68; union-local 69.6 /
  0.80; full 84.4 / 1.00.
- The 200-state budget is used in the formal block.

## Method

- Environment: Phase 2c per-crew one-report channel, radius 10.
- Sample states from report-greedy rollouts; enumerate report tuples from each
  crew's visible targets plus None.
- For each tuple, clone the state, set reports, continue with report-greedy, and
  label the final score.
- Features: report-channel observation + 3×5 report one-hot.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0.
- Execution: choose the highest-predicted report tuple; act with report-greedy.
- Training: 100 report-greedy episodes, at most 200 states.
- Evaluation: seeds 110150–110154, 5 episodes each.
- Baselines: report greedy, report assigned, local single, random; union-local
  and full-view assigned oracles.

## Gates

| Gate | Threshold |
|---|---|
| H1 report teacher | report greedy success ≥0.60 |
| H2 learned gap | joint reporter ≥ random +10 |
| H3 learned success | joint reporter success ≥0.60 |
| H4 beats report greedy | joint reporter ≥ report greedy +10 |
| H5 near union-local | joint reporter ≥ 0.90 × union-local |
| H6 cost/replay | rows/states/seconds reported; frozen hash unchanged |

## Freeze rule

- All gates pass: positive learned reporter; no automatic benchmark freeze.
- H3/H4/H5 fail: report selection is not learned at this representation; close
  the reporter line. A different communication action or exploration model is a
  new pre-registration.
- H1/H6 fail: contract/reporting issue.
- Do not tune state sampling, tuple features, model, or budget on test.

## Do not

- Freeze the Phase 2c task.
- Tune report tuples or gates after the formal block.
- Retune 0163.
