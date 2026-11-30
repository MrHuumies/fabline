# Experiment 0120 — Grammar-aware layout action policy

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** generative / grammar-aware baseline
- **Task:** `factory.layout.grammar.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/layout_actions.py`
- **CLI:** `python -m fabline layout-actions`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118, 0119

## Question

Can a grammar-aware rewrite-action policy match the random grammar's diversity
and novelty while preserving validity? The token n-gram failed (0119); this
policy selects rewrite actions, so validity is guaranteed by construction.

## Policies

- **random_action**: the 0118 random grammar, one sample per seed.
- **frequency_action**: counts `(step, belt_count) -> (kind, index)` from train
  layouts and samples from those counts with random fallback.
- **biased_action**: always diamond at belt index 0; a diversity-collapse
  control.

## Setup

- Configurations: ingot 14, gear 16.
- Train layouts: 2,000.
- Samples: 200 per policy/configuration.
- Pilot seed start: 10,000.
- Formal seed start: 30,000.
- Metrics: validity, unique ratio, novelty vs train.

## Gates

| Gate | Threshold |
|---|---|
| H1 random validity | random ≥0.99 |
| H2 frequency validity | frequency ≥0.99 |
| H3 frequency diversity | frequency unique ratio ≥0.80 × random |
| H4 frequency novelty | frequency novelty ≥0.80 × random |
| H5 biased collapse | biased unique ratio ≤0.25 × random |
| H6 reported | configs/counts/policies reported |

## Freeze rule

- All gates pass: report a positive grammar-aware baseline. A neural/graph
  generative benchmark is a separate decision; do not freeze a benchmark here.
- H2–H5 fail: report a negative or mixed result; do not tune the counts,
  sampler, configs, or seeds.
- H1 fails: the random grammar/audit is invalid; fix it first.

## Analysis

- Report validity, unique ratio, and novelty for random, frequency, and biased.
- Report the biased collapse as a control.
- Positive/negative results go first.
- This is a method audit, not a new benchmark task.
