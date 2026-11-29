# Experiment 0106 — Nonlinear transition and sequence-value planning

- **Status:** preregistered
- **Date:** 2026-11-29
- **Type:** planning/world-model follow-up
- **Task:** `factory.planning.triage.v1` (debug/P3; not a frozen benchmark)
- **Code:** `src/fabline/harness/planning_nonlinear.py`
- **CLI:** `python -m fabline planning-nonlinear`
- **Benchmark:** none; `factory-v0.2` unchanged
- **Related:** experiments 0076, 0083, 0085, 0086

## Question

Can **nonlinear** transition or sequence-value models survive planning where the
linear transition family failed? The linear results are closed: one-step
162/0.20, ensemble 184/0.40, two-step 188/0.40, true CEM 442/1.00. A nonlinear
model is the next pre-registration, not a tune.

## Hypotheses

- An MLP transition model has better one-step fit than the ridge model but may
  still compound in three-step rollout.
- An MLP **sequence-value** model, trained on initial state + three actions →
  final score, ranks sequences well enough for CEM to reach the true-CEM band.
- At least one nonlinear planner clears the model-planning and success gates.

## Conditions

| Condition | Model |
|---|---|
| cem_linear | ridge delta transition (reference) |
| cem_nn_transition | MLP delta transition + CEM |
| cem_nn_sequence | MLP sequence-value head + CEM |
| cem_true | true simulator CEM |
| random_shooting_true | true simulator random shooting |
| scripted_greedy / scripted_aware | scripted references |
| oracle | exhaustive true-simulator argmax |

The MLP models use the same state/action encoding as the linear model:
25-feature crew-replan state, phase one-hot, 20-way action one-hot. The sequence
head uses the initial state plus the 3-action sequence.

## Seeds and budgets

- Train: 56,000–56,007 (8 seeds); eval: 57,000–57,001; planning: 55,000–55,004.
- MLP transition: hidden (128, 128), Adam, max 500 iterations, fixed seed 0.
- MLP sequence: hidden (128, 128), Adam, max 500 iterations, fixed seed 0.
- CEM: population 32, elites 8, 6 iterations; the same random stream is used
  for each model condition on a given planning seed.
- The pilot block (52,000/53,000/49,000) is used only for debugging; formal
  results use the fresh block above.

## Gates

| Gate | Threshold |
|---|---|
| H1 nonlinear transition quality | one-step MSE <0.5 × copy |
| H2 nonlinear over linear | best NN CEM ≥ linear CEM +10 |
| H3 model planning | best NN CEM ≥ true CEM −10 |
| H4 success | best NN success ≥0.60 |
| H5 frozen benchmark | `factory-v0.2` unchanged |

## Freeze rule

- H1–H5 pass: report a positive nonlinear planning result; a new benchmark
  version or baseline is a follow-up decision.
- H3/H4 fail: report a negative; close the nonlinear transition line at this
  budget. Do not tune the MLP, sequence encoding, CEM, or seeds after the formal
  block.
- Negative results go first.

## Analysis

- Report one-step MSE/copy, done accuracy, rollout MSE, sequence MSE, and
  Spearman rank correlation.
- Report all planner scores, CIs, success, sequences, and cost.
- Compare against the closed linear results as a reference, not a new baseline.
