# Benchmark card — factory-v0.19

- **Status:** frozen; causal-hidden-node tier; **standard**
- **Version:** 0.19.0
- **Package release:** 0.20.0
- **Date:** 2026-12-01
- **World:** task-layer causal graph; default factory world unchanged
- **Plan:** `hidden-node-v0.19`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-v19 --out results/factory-v0.19`
- **Check:** `python -m fabline benchmark-v19 --out results/factory-v0.19 --check-expected benchmarks/factory-v0.19/expected/summary.json`
- **Predecessor:** `factory-v0.18` and earlier benchmarks remain immutable

## What is frozen

One **hidden-node identity recovery** task:

| Task | Kind | Status | Observation | Label / metric |
|---|---|---|---|---|
| hidden-node | causal / latent identity | **standard** | 16 intervention responses on 10 observed nodes; unknown hidden count | hidden partition, count, edges; ARI + count + edge F1 + exact |

Train has two hidden confounders, validation three, test four; child sets are
disjoint. A count-aware decoder estimates the hidden count spectrally, then
chooses the pair-score threshold that yields that many groups.

## Formal result

Train families 0/1 (80 graphs each, seeds 130000/131000); validation family 2
(40, 132000); test family 3 (80, 133000). 12,600 candidate pairs; positive rate
0.1288.

| Model | Hybrid ARI | Count | Edge F1 | Exact | Threshold count | Threshold exact |
|---|---:|---:|---:|---:|---:|---:|
| correlation | 0.816 | 0.562 | 0.840 | 0.350 | 0.325 | 0.213 |
| combined logistic | 0.858 | 0.637 | 0.871 | 0.500 | 0.350 | 0.313 |
| combined GBDT | 0.826 | 0.500 | 0.822 | 0.412 | 0.313 | 0.263 |
| combined MLP | **0.872** | **0.613** | **0.871** | **0.550** | 0.287 | 0.263 |
| oracle-k MLP | 0.874 | 0.625 | 0.874 | 0.562 | — | — |

Selected: combined MLP by validation count → exact → ARI.

Gates:

| Gate | Result |
|---|---|
| H1 hidden count | **pass**, 0.613 |
| H2 identity recovery | **pass**, 0.872 |
| H3 edge F1 | **pass**, 0.871 |
| H4 exact identity | **pass**, 0.550 |
| H5 count gain | **pass**, 0.613 > 0.287 |
| H6 exact gain | **pass**, 0.550 > 0.263 |
| H7 combined gain | **pass**, +0.056 |
| H8 oracle-k retention | **pass**, 0.613 ≥ 0.5625 |
| H9 replay/hash | pass |

## Why standard

All nine gates pass under the count-aware decoder. The 0134 threshold decoder
is a challenge (count 0.313, exact 0.263); the 0135 decoder lifts count to 0.613
and exact identity to 0.550 while preserving ARI and edge F1. The oracle-k gap
is small (0.613 vs 0.625 count; 0.550 vs 0.562 exact).

## Baselines

- Correlation-only hybrid decoder.
- Combined logistic / GBDT / MLP: pair features + correlation.
- Threshold decoder (0134) as the count-awareness ablation.
- Oracle-k hybrid as the decoder upper bound.
- Model selection uses validation hidden-count accuracy, then exact identity,
  then ARI.

## Caveats

- The standard is **decoder-specific**: the threshold decoder remains a
  challenge. Do not report the standard without the count-aware decoder.
- Disjoint child sets only; overlapping children and hidden-hidden edges are out
  of scope.
- Known observed node set; hidden count is 2/3/4 by split.
- Task layer, not canonical world state.
- Hand-crafted pair features and standard classifiers, not an end-to-end GNN.
- Package release 0.20.0; benchmark version (0.19.0) and package version differ by design.
- One held-out topology family.

## Changelog

- 2026-12-01 — hidden-node identity standard freeze under the 0135 count-aware
  decoder.
