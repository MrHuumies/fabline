# Experiment 0121 — GRU token layout generation

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** generative / method boundary
- **Task:** `factory.layout.grammar.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/layout_gru.py`
- **CLI:** `python -m fabline layout-gru`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118–0120

## Question

Can a small GRU learn to generate valid splitter/merger layout token sequences?
The n-gram failed (0119); the GRU can model longer context. If it also fails,
unconstrained neural token generation is closed and a grammar-aware decoder is
required.

## Method

- Token sequence: `(`/`)` series, `[`/`]` parallel, module letters, `X` EOS.
- Model: embedding 32, GRU hidden 96, linear token head; teacher-forced next
  token; Adam 1e-3.
- Training: 2,000 layouts per configuration.
- Samples: 200 per configuration.
- Configurations: ingot 14, gear 16.
- Baselines: random grammar.
- Metrics: parse, validity, target/budget, unique ratio, novelty.

## Seeds and budgets

- Pilot: seed start 10,000, 1,000 layouts, 8 epochs, 100 samples.
  GRU parse 0.44 (gear) / 0.10 (ingot), validity 0.06 / 0.05; random grammar
  1.00 valid.
- Formal: seed start 30,000, 2,000 layouts, 12 epochs, 200 samples.

## Gates

| Gate | Threshold |
|---|---|
| H1 random grammar | validity ≥0.99 |
| H2 GRU parse | ≥0.80 |
| H3 GRU validity | ≥0.80 |
| H4 target/budget | ≥0.80 each |
| H5 diversity | unique ratio ≥0.50 among valid |
| H6 novelty | ≥0.20 among valid |
| H7 reported | configs/budget reported |

## Freeze rule

- All gates pass: report a positive neural token-generation result; a benchmark
  is a separate decision.
- H1 passes and H2–H6 fail: report a negative boundary. Close unconstrained
  GRU/token generation; a grammar-aware decoder is required.
- H1 fails: invalid audit; fix it first.
- Do not tune the GRU, tokenization, epochs, or seeds after the formal block.

## Analysis

- Report parse/validity/target/budget, unique ratio, and novelty for random and
  GRU.
- Negative results go first.
- This is a method audit, not a new benchmark task.
