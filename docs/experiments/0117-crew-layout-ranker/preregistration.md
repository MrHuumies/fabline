# Experiment 0117 — Rollout ranker on twin-line layouts

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** multi-agent / learned assignment under layout shift
- **Task:** `factory.power.crew-coordination.v1` (twin-line debug/P2; no frozen benchmark)
- **Code:** `src/fabline/harness/crew_ranker.py`
- **CLI:** `python -m fabline crew-layout-ranker`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** experiments 0046, 0047, 0116

## Question

Does the rollout-labeled action ranker transfer from the fixed 16×8 two-crew
layout to the harder twin-line layout with randomized crew B? The 0046 block has
oracle 441, greedy 419, nearest 361, and tabular Q 217; success is limited by
unsolvable layouts.

## Method

- Twin-line layout: 32×16 `random_gear`, random crew B at distance ≥8,
  success score 400, power capacity 24.
- For each training seed, wait for warning, simulate every legal joint
  assignment, and train a GBDT ranker on warning observation + action one-hot.
- Training: 150 seeds, 80000–80149.
- Evaluation: seeds 9000–9009 (the 0046 block), one episode each.
- Baselines: nearest, greedy, oracle.
- The ranker is the same method as 0116, not a new model.

## Pilot

Pilot on seeds 8000–8004: ranker 484/0.8, greedy 484/0.8, nearest 440/0.8.
The pilot is positive on score, but success is 0.8.

## Gates

| Gate | Threshold |
|---|---|
| H1 beats nearest | ranker score ≥ nearest +10 |
| H2 beats greedy | ranker score ≥ greedy |
| H3 learned success | ranker success ≥0.85 |
| H4 cost reported | rows/layouts/model reported |

## Freeze rule

- All gates pass: report a positive layout-shift assignment result; do not
  freeze a benchmark without a separate review.
- H1/H2 pass and H3 fails: report a **mixed** result; the score transfers but
  the success gate is unmet. Do not lower H3.
- H1/H2 fail: report a negative; close the ranker layout line.
- Do not tune the layout, seeds, features, model, or budget after the formal
  block.

## Analysis

- Report score, 95% CI, success, and cost for every policy.
- Report the unsolvable-layout caveat.
- Negative/mixed results go first.
- This is a method experiment, not a new task.
