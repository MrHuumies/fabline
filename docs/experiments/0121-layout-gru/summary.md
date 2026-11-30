# Experiment 0121 — GRU token layout generation

- **Status:** complete (negative boundary; unconstrained neural token generation closed)
- **Date:** 2026-11-30
- **Type:** generative / method boundary
- **Task:** `factory.layout.grammar.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/layout_gru.py`
- **CLI:** `python -m fabline layout-gru`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118–0120

## Result in one paragraph

**A small GRU improves on n-grams but still cannot generate the grammar
reliably.** On 200 samples per configuration, the GRU parses **63%** of gear
layouts and **48.5%** of ingot layouts; only **43.5% / 29.5%** are valid. The
random grammar is **100%** valid. H2 (parse), H3 (validity), and H4
(target/budget) fail; H5/H6 pass only on the valid subset. Unconstrained neural
token generation is closed. A grammar-aware decoder is required.

## Setup

- Token sequence: `(`/`)` series, `[`/`]` parallel, module letters, `X` EOS.
- Model: embedding 32, GRU hidden 96, linear token head; teacher-forced next
  token; Adam 1e-3.
- Train: 2,000 layouts per configuration; 12 epochs.
- Samples: 200 per configuration.
- Configurations: ingot 14, gear 16.
- Formal seed start: 30,000.
- Baselines: random grammar.

## Formal results

| Configuration | Model | Parse | Valid | Budget | Unique ratio | Novelty |
|---|---|---:|---:|---:|---:|---:|
| ingot 14 | random | 1.000 | 1.000 | 1.000 | 0.465 | 0.097 |
| ingot 14 | GRU | 0.485 | 0.295 | 0.295 | 0.627 | 0.541 |
| gear 16 | random | 1.000 | 1.000 | 1.000 | 0.570 | 0.193 |
| gear 16 | GRU | 0.630 | 0.435 | 0.435 | 0.644 | 0.607 |

## Gates

| Gate | Result |
|---|---|
| H1 random grammar | **pass**, 1.000 |
| H2 GRU parse | **fail**, 0.485 / 0.630 |
| H3 GRU validity | **fail**, 0.295 / 0.435 |
| H4 target/budget | **fail**, 0.295 / 0.435 |
| H5 diversity | pass only on valid subset |
| H6 novelty | pass only on valid subset |
| H7 reported | pass |

## Interpretation

- **The GRU is better than the n-gram** (0.5–2.5% validity → 29–44%) but still
  far from a valid generator.
- **Syntax is the bottleneck.** The model can produce plausible local token
  sequences but does not close brackets or respect the module budget reliably.
- **Do not add a GRU token benchmark.** A model with 30–44% validity is not a
  useful baseline; the random grammar remains the ceiling.
- **The grammar-aware action policy (0120) is the valid path.** Action-level
  generation guarantees validity; the next step is a neural/graph policy over
  actions or a series-parallel model.
- **No benchmark change.** Frozen ladder unchanged.

## Next

1. Do not tune 0121 or add a token/GRU benchmark.
2. A neural policy over rewrite actions is the next generative model.
3. A graph/series-parallel generative model is the second option.
4. Splitter/merger world entities and throughput simulation remain separate
   follow-ups.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/layout_gru.py`
- Raw results: `results/layout-gru/` (ignored)
