# Experiment 0176 — Fixed-window GRU BC/DAgger on randomized-target search

- **Status:** preregistered
- **Date:** 2026-12-05
- **Type:** world #2 / recurrent partial-observation method
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_random_search_gru_bc.py`
- **CLI:** `python -m fabline drone-random-search-gru-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0071, experiments 0173–0175

## Question

Does a small GRU over a fixed observation window improve behavior cloning and
DAgger on randomized-target search relative to a matched-budget frame-stack MLP?

## Pilot (disclosed)

- GRU: 12-step window, hidden 64, 10 epochs, 20 teacher episodes, 1 DAgger round
  ×10.
- Teacher sweep: **10.3918 / 1.00 / 483.8 steps / 0.00 collisions**.
- GRU BC: **7.2504 / 0.70 / 1266.7 steps / 0.00 collisions**.
- GRU DAgger: **10.3918 / 1.00 / 516.2 steps / 0.00 collisions**.
- Matched-budget frame-stack reference: BC 1.5343 / 0.15; DAgger 9.8853 / 0.95.
- Full-budget frame-stack reference (0175): BC 0.50 with 100 teacher episodes.
- The pilot is positive; the formal block reuses the 20 standard seeds and is a
  deterministic budget audit, not a generalization estimate.

## Method

- Task: randomized target y ~ U(20,80), hidden beyond 30 units.
- Observation: 12-step window of the 28-feature local observation (336 inputs).
- Model: one-layer GRU (hidden 64) + linear 2-action head; 10 epochs, batch 32,
  Adam, learning rate 1e-3, seed 0. Fixed-window recurrence, not full-episode
  hidden state.
- Training: 20 teacher episodes; 1 DAgger round ×10.
- Evaluation: seeds 110150–110169, one episode each.
- Baselines: hover, random, privileged PD, teacher sweep, GRU BC, GRU DAgger.
  Frame-stack and feedforward results are references from 0175/0174.
- Replay: GRU DAgger actions on seed 110150 with the random-target layout
  reproduce the final state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 GRU BC improves | GRU BC ≥0.50 |
| H3 GRU DAgger success | GRU DAgger ≥0.90 |
| H4 near teacher score | GRU DAgger ≥0.90 × teacher score |
| H5 replay/hash | exact |
| H6 cost | rows/episodes/seconds reported |

## Freeze rule

- All gates pass: positive recurrent comparison; no automatic benchmark freeze.
- H1 fails: teacher/task issue; stop.
- H2 fails: GRU BC does not beat the matched frame-stack 0.15 reference; report a
  negative/mixed result.
- H3/H4 fail: GRU DAgger does not recover; report.
- H5 fails: determinism/replay issue; stop and fix.
- H6 fails: reporting issue.
- Do not tune window, hidden size, epochs, learning rate, DAgger rounds, seeds,
  target range, beacon, or sweep path on test.

## Do not

- Freeze a drone benchmark.
- Claim a full-episode recurrent policy; this is a fixed-window GRU.
- Claim recurrent models are generally better from one task.
- Add new layouts, sensors, or multi-agent coverage in this experiment.
