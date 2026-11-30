# Experiment 0120 — Grammar-aware layout action policy

- **Status:** complete (positive baseline; no benchmark freeze)
- **Date:** 2026-11-30
- **Type:** generative / grammar-aware baseline
- **Task:** `factory.layout.grammar.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/layout_actions.py`
- **CLI:** `python -m fabline layout-actions`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118, 0119

## Result in one paragraph

**A grammar-aware frequency policy preserves validity and diversity.** On fresh
seeds, the frequency policy is **100% valid**, with unique ratios **0.44
(ingot 14)** and **0.54 (gear 16)** versus random grammar **0.465 / 0.57**, and
novelty **0.273 / 0.380** versus **0.097 / 0.193**. The biased
always-diamond-at-zero control collapses to **1** layout. All six gates pass.
This is a positive count-based baseline, not a frozen benchmark; a neural or
graph generative model is the next slice.

## Policies

- **random_action**: 0118 random grammar.
- **frequency_action**: counts `(step, belt_count) -> (kind, index)` from 2,000
  train layouts; samples with random fallback.
- **biased_action**: always diamond at belt index 0; diversity-collapse control.

## Formal results

Seed start 30,000; 200 samples per policy/configuration.

| Configuration | Policy | Valid | Unique ratio | Novelty |
|---|---|---:|---:|---:|
| ingot 14 | random | 1.000 | 0.465 | 0.097 |
| ingot 14 | frequency | 1.000 | 0.440 | 0.273 |
| ingot 14 | biased | 1.000 | 0.005 | 0.000 |
| gear 16 | random | 1.000 | 0.570 | 0.193 |
| gear 16 | frequency | 1.000 | 0.540 | 0.380 |
| gear 16 | biased | 1.000 | 0.005 | 0.000 |

## Gates

| Gate | Result |
|---|---|
| H1 random validity | **pass**, 1.000 |
| H2 frequency validity | **pass**, 1.000 |
| H3 frequency diversity | **pass**, ≥0.80 × random |
| H4 frequency novelty | **pass**, ≥0.80 × random |
| H5 biased collapse | **pass**, 1 layout |
| H6 reported | pass |

## Interpretation

- **Grammar-aware actions solve validity.** Every sampled layout is valid by
  construction, unlike the token n-gram (0.5–2.5% valid).
- **The frequency policy preserves diversity.** It is within 80% of the random
  grammar's unique ratio and has higher novelty on the held-out seed block.
- **The biased control collapses.** Always choosing the same rewrite gives one
  layout, so the diversity gate is discriminative.
- **This is a count baseline, not a neural model.** A neural/graph policy is a
  method follow-up. No benchmark freeze: the task is shallow for a count model
  and the random grammar is a strong ceiling.
- **The pilot held.** Pilot unique 0.515/0.635, novelty 0.282/0.315; formal
  0.440/0.540, 0.273/0.380.

## Next

1. Do not tune 0120 or freeze a benchmark on the count policy.
2. A neural/grammar-aware policy or graph generative model is the next method
   slice.
3. Keep the random grammar as the valid ceiling.
4. Splitter/merger world entities and a throughput simulator remain separate
   follow-ups.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/layout_actions.py`
- Raw results: `results/layout-actions/` (ignored)
