# Experiment 0180 — True online GRU BC/DAgger on randomized search

- **Status:** preregistered
- **Date:** 2026-12-08
- **Type:** world #2 / recurrent method comparison
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_online_gru.py`
- **CLI:** `python -m fabline drone-online-gru`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0071, experiments 0173–0176, 0179

## Question

Does a persistent hidden-state GRU — trained on full episode sequences and
rolled out online — improve over the fixed-window GRU at the matched 20-episode
BC / 2×20 DAgger budget?

## Pilot (disclosed)

- True online GRU: 20 teacher episodes, 2×20 DAgger, hidden 64, 10 epochs,
  batch 8, learning rate 1e-3.
- Online BC: **0.00 success / 0.0291 score / 1265.7 steps / 0.60 collisions**.
- Online DAgger: **0.45 success / 4.8458 / 1581.8 steps / 0.00 collisions**.
- Teacher: 1.00; fixed-window GRU reference (0176): BC 0.70, DAgger 1.00.
- Training: 10,154 teacher rows; 81,454 DAgger rows; 340.5 s.
- The pilot is negative. The formal block is still run to record the result and
  close the true-online line at this budget; no tuning is allowed.

## Method

- Task: randomized target y ~ U(20,80), hidden beyond 30 units.
- Model: one-layer GRU with persistent hidden state, hidden 64, linear 2-action
  head; 10 epochs, batch 8, Adam, learning rate 1e-3.
- Training: 20 teacher episodes; 2 DAgger rounds ×20 online student episodes.
- Evaluation: seeds 110150–110169, one episode each.
- Baselines: hover, random, privileged PD, teacher sweep, online GRU BC, online
  GRU DAgger. Fixed-window GRU results are the 0176 reference.
- Replay: online DAgger actions on seed 110150 reproduce the final state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 online BC success | online BC ≥0.70 |
| H3 online DAgger success | online DAgger ≥0.90 |
| H4 near teacher score | online DAgger ≥0.90 × teacher score |
| H5 replay/hash | exact |
| H6 cost | rows/episodes/seconds reported |

## Freeze rule

- All gates pass: positive online-recurrence result; no automatic benchmark
  freeze.
- H1 fails: task/teacher issue; stop.
- H2/H3 fail: the true online model is worse than the fixed-window baseline at
  the matched budget. Report the negative result and close this line at this
  representation/budget.
- H4 fails: online DAgger succeeds but is far below teacher score; report.
- H5 fails: determinism/replay issue; stop and fix.
- H6 fails: reporting issue.
- Do not tune hidden size, epochs, batch size, DAgger rounds, or target task on
  test after a negative result.

## Do not

- Freeze a drone benchmark.
- Claim persistent recurrence is generally worse or better from one budget.
- Hide the pilot failure.
- Add new layouts, sensors, or multi-agent coverage in this experiment.
