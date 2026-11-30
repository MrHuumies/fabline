# Experiment 0116 — Rollout-ranked two-crew assignment

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** multi-agent / learned assignment
- **Task:** `factory.power.crew-coordination.v1` (debug/P2; no frozen benchmark)
- **Code:** `src/fabline/harness/crew_ranker.py`
- **CLI:** `python -m fabline crew-ranker`
- **Benchmark:** none; `factory-v0.6` and the frozen ladder unchanged
- **Related:** experiments 0042, 0044

## Question

Can a learned action ranker match the scripted nearest/oracle assignment on the
two-crew task? The existing Q is 225.5/0.835 on the 40-seed robustness block;
nearest is 255.5/0.975 and oracle 260/1.00.

## Method

- For each training seed, wait until the warning tick, enumerate every legal
  joint assignment, and simulate it to the final score.
- Features: 26-feature warning-time observation + 16-way action one-hot.
- Model: HistGradientBoostingRegressor(max_iter=200, random_state=0).
- Policy: choose the highest-ranked legal action; wait (noop) before warning.
- This is a rollout-labeled ranker, not pure RL. It uses the simulator on train
  seeds only; test seeds are held out.

## Seeds and budgets

- Pilot: train 25000–25149, test 3000–3039. Ranker 260/1.00; nearest 255.5/
  0.975; greedy 245/0.925; Q 225.5/0.835; oracle 260/1.00.
- Formal: train 26000–26149, test 3000–3039.
- Training rows: ~1,900; train episodes: 150 attempted, ~145 valid.
- Evaluation: one episode per seed.

## Gates

| Gate | Threshold |
|---|---|
| H1 learned success | ranker success ≥0.95 |
| H2 beats nearest | ranker score ≥ nearest |
| H3 oracle parity | ranker score ≥ oracle −5 |
| H4 cost reported | rows/episodes/model reported |

## Freeze rule

- All gates pass: report a positive multi-agent assignment result. Do **not**
  freeze a benchmark: nearest already solves 0.975 and the action space is 16;
  a harder layout/seed split would be a new benchmark.
- H1/H2/H3 fail: report a negative or mixed result; do not tune the features,
  model, seeds, or budget.
- Do not change `factory-v0.6` or any frozen benchmark.

## Analysis

- Report score, 95% CI, success, and travel for every policy.
- Report the shallow-task caveat explicitly.
- Negative or mixed results go first.
- This is a method experiment, not a new task.
