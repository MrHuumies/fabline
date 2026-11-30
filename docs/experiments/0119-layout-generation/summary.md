# Experiment 0119 — Token-level layout generation audit

- **Status:** complete (negative boundary; n-gram line closed)
- **Date:** 2026-11-30
- **Type:** generative / method boundary
- **Task:** `factory.layout.grammar.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/tasks/layout_tokens.py`,
  `src/fabline/harness/layout_generation.py`
- **CLI:** `python -m fabline layout-generation`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiment 0118

## Result in one paragraph

**Unconstrained token n-grams cannot generate valid splitter/merger layouts.**
On 200 samples per configuration, the order-3 n-gram parses **5.5%** of gear
layouts and **3.0%** of ingot layouts; only **2.5% / 0.5%** are valid. The random
grammar is **100%** valid and produces 114 / 93 unique layouts. H1 (random
grammar) passes; H2 (parse) and H3 (validity) fail; H4/H5 are vacuously true on
the few valid samples. The n-gram line is closed. A grammar-aware decoder or
graph model is required.

## Setup

- Train: 2,000 layouts per configuration.
- Samples: 200 per model/configuration.
- Configurations: ingot 14, gear 16.
- Token sequence: `(`/`)` series, `[`/`]` parallel, module letters, `X` EOS.
- Model: order-3 n-gram with sampled transitions.
- Random grammar: direct generator.
- Formal seed start: 30,000.

## Formal results

| Configuration | Model | Parse | Valid | Unique ratio | Novelty |
|---|---|---:|---:|---:|---:|
| ingot 14 | random grammar | 1.000 | 1.000 | 0.465 | 0.097 |
| ingot 14 | n-gram | 0.030 | 0.005 | 1.000 | 1.000 |
| gear 16 | random grammar | 1.000 | 1.000 | 0.570 | 0.193 |
| gear 16 | n-gram | 0.055 | 0.025 | 0.600 | 1.000 |

## Gates

| Gate | Result |
|---|---|
| H1 random grammar | **pass**, 1.000 |
| H2 n-gram parse | **fail**, 0.030 / 0.055 |
| H3 n-gram validity | **fail**, 0.005 / 0.025 |
| H4 diversity | pass only on the tiny valid subset |
| H5 novelty | pass only on the tiny valid subset |
| H6 reported | pass |

## Interpretation

- **The grammar is content-ready; the model is not.** 0118 showed hundreds of
  unique valid layouts; this audit shows an unconstrained token model does not
  learn the nested syntax.
- **Structural tokens are not the issue.** The token collision (`S` series vs
  `S` splitter) was fixed before the formal run; the failure is syntax learning,
  not tokenization.
- **Do not add a token n-gram benchmark.** A model that parses 3–5% of samples
  is not a useful baseline.
- **Next model class:** grammar-aware decoder (rewrite actions) or a
  graph/series-parallel model with validity-preserving decoding.
- **No benchmark change.** The frozen ladder is unchanged.

## Next

1. Do not tune 0119 or add a token n-gram benchmark.
2. A grammar-aware rewrite-action generator is the next model slice.
3. A graph/series-parallel generative model is a second option.
4. Keep the random grammar as the valid ceiling and the 0118 content audit as
   the grammar evidence.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/tasks/layout_tokens.py`,
  `src/fabline/harness/layout_generation.py`
- Raw results: `results/layout-generation/` (ignored)
