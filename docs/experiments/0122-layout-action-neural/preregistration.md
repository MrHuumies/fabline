# Experiment 0122 — Neural rewrite-action layout policy

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** generative / neural action policy
- **Task:** `factory.layout.grammar.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/layout_action_neural.py`
- **CLI:** `python -m fabline layout-action-neural`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118–0121

## Question

Can a small MLP policy over rewrite actions match the random grammar and the
count-based frequency policy on validity, diversity, and novelty? Validity is
guaranteed by construction; the test is whether a neural sampler collapses or
matches the distribution.

## Method

- Actions: `(kind, belt_index)` at each step; `apply` by `_replace_belt`.
- Features: target one-hot, budget, step, belt count, previous kind/index.
- Model: MLP 64×64; kind head (2), index head (32); Adam 1e-3; 60 epochs.
- Train: 2,000 layouts per configuration, two configurations.
- Samples: 200 per policy/configuration.
- Baselines: random grammar, frequency action, biased action (collapse control).
- Metrics: validity, unique ratio, novelty.

## Seeds and budgets

- Pilot: seed start 30,000, 200 layouts, 20 samples, 5 epochs.
  Neural 100% valid, unique 0.95/1.00, novelty 0.737/0.750; frequency
  0.75/1.00; random 0.70/0.85; biased 1 layout. All gates pass.
- Formal: seed start 40,000, 2,000 layouts, 200 samples, 60 epochs.

## Gates

| Gate | Threshold |
|---|---|
| H1 random validity | ≥0.99 |
| H2 neural validity | ≥0.99 |
| H3 neural diversity | ≥0.80 × random unique ratio |
| H4 neural novelty | ≥0.80 × random novelty |
| H5 frequency match | ≥0.80 × frequency unique ratio |
| H6 biased collapse | ≤0.25 × random unique ratio |
| H7 reported | configs/budget reported |

## Freeze rule

- All gates pass: report a positive neural action-policy baseline. Do not
  freeze a benchmark; random/frequency/neural are all strong and the task is a
  distribution-matching control.
- H2–H5 fail: report a negative/mixed boundary; do not tune the model/features.
- H1 fails: invalid audit; fix it first.

## Analysis

- Report validity, unique ratio, and novelty for random, frequency, neural, and
  biased.
- Explicitly compare neural vs frequency and vs random.
- Positive/negative results go first.
- This is a method audit, not a new benchmark task.
