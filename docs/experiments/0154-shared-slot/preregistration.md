# Experiment 0154 — Per-step slot critic on the shared bay

- **Status:** preregistered
- **Date:** 2026-12-02
- **Type:** multi-agent / per-step centralized critic
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** `src/fabline/harness/crew_shared_slot.py`
- **CLI:** `python -m fabline crew-shared-slot`
- **Benchmark:** no change; `factory-v0.6` remains frozen; shared bay is not
  frozen
- **Related:** experiments 0149 (audit), 0151 (assignment hybrid), 0153
  (one-shot assignment critic)

## Question

Can a per-step centralized critic choose which crew gets the single shared
repair slot, improving on the 0151 assignment hybrid and approaching the
scripted assigned ceiling? Assignment and movement stay scripted; only the slot
choice is learned.

## Pilot (disclosed)

- 100 assigned-teacher episodes, 200 multi-adjacent states, 415 choice rows.
- Features: 35-feature state + 3-way crew one-hot.
- Label: final score from a forced-choice rollout followed by the assigned
  teacher.
- Model: HistGradientBoostingRegressor, 200 iterations.
- Test: 75.6 / 1.00; assigned 84.4 / 1.00; 0151 hybrid 46.0 / 0.88; factored BC
  23.6 / 0.36; random 0.0.

## Method

- Collect states from assigned-teacher episodes where more than one crew is
  adjacent to a failed target.
- For each eligible crew, clone the state, force that crew to repair and the
  others to wait for one step, then continue with the assigned teacher; label
  the final score.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0.
- Execution: assigned teacher actions; when more than one crew is adjacent,
  the critic chooses the repairing crew and the others wait.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.
- Baselines: single, greedy, assigned, random (0149); factored BC 23.6 (0150);
  assignment hybrid 46.0 (0151).

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | assigned success ≥0.60 |
| H2 critic gap | slot critic ≥ random +10 |
| H3 critic success | slot critic success ≥0.60 |
| H4 beats assignment hybrid | slot critic ≥ 46.0 +10 |
| H5 approaches assigned | slot critic ≥ 0.75 × assigned score |
| H6 cost/replay | rows/states/seconds reported; frozen hash unchanged |

## Freeze rule

- All gates pass: positive per-step slot-critic hybrid; no automatic benchmark
  freeze.
- H4 fails: partial; slot critic does not beat the assignment hybrid.
- H5 fails: report the gap to scripted control.
- H3 fails: negative learned coordination head.
- H1/H6 fail: contract/reporting issue.
- Do not tune features, state sampling, forced rollouts, or budget on test.

## Do not

- Claim this is end-to-end learned control.
- Freeze the shared-bay task.
- Retune 0149/0151/0153.
