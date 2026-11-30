# Experiment 0119 — Token-level layout generation audit

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** generative / method boundary
- **Task:** `factory.layout.grammar.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/tasks/layout_tokens.py`,
  `src/fabline/harness/layout_generation.py`
- **CLI:** `python -m fabline layout-generation`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiment 0118

## Question

Can an unconstrained n-gram token model generate valid splitter/merger layouts?
The random grammar is a valid ceiling; the token model sees `S/E/P/Q` nesting
and module tokens. If it cannot parse or validate, a grammar-aware decoder or
graph model is required.

## Method

- Train layouts: 2,000 per configuration.
- Samples: 200 per model/configuration.
- Configurations: ingot 14, gear 16.
- Token sequence: `S`/`E` series, `P`/`Q` parallel, module letters, `X` EOS.
- Model: order-3 n-gram with add-nothing sampling from training counts.
- Random grammar: direct generator from 0118.
- Metrics: parse rate, validity rate, target rate, budget rate, unique ratio,
  novelty vs train.
- No model is conditioned on target/budget; each configuration has its own
  model. A conditional prefix is a follow-up.

## Seeds

- Pilot: seed start 10000; n-gram parse 0.04 (gear) / 0.025 (ingot),
  validity 0.02 / 0.01; random grammar validity 1.00.
- Formal: seed start 30000.
- 2,000 train layouts and 200 samples per configuration.
- Sampling RNG fixed at `seed_start + 7919`.

## Gates

| Gate | Threshold |
|---|---|
| H1 random grammar | random validity ≥0.99 |
| H2 n-gram parse | parse rate ≥0.80 |
| H3 n-gram validity | validity ≥0.80 |
| H4 diversity | unique ratio ≥0.50 among valid samples |
| H5 novelty | novelty ≥0.20 among valid samples |
| H6 reported | configs, counts, model order reported |

## Freeze rule

- All gates pass: report a positive token-generation result; a benchmark is a
  separate decision.
- H1 passes and H2–H5 fail: report a negative boundary. Token n-grams are not a
  viable layout generator; a grammar-aware decoder or graph model is required.
  Do not add a model benchmark on this failure.
- H1 fails: the random grammar or audit is invalid; fix it first.
- Do not tune the token order, training size, samples, or seeds after the
  formal block.

## Analysis

- Report parse/validity/target/budget, unique ratio, and novelty for random and
  n-gram.
- Negative results go first.
- This is a method audit, not a new benchmark task.
