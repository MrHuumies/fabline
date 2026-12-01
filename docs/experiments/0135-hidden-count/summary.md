# Experiment 0135 — Count-aware hidden-node decoder

- **Status:** complete (positive; standard under this decoder; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** causal / decoder method
- **Task:** `factory.causal.hidden-node.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_count.py`
- **CLI:** `python -m fabline hidden-count`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0057, experiment 0134

## Result in one paragraph

**A count-aware decoder fixes the 0134 hidden-count bottleneck.** The selected
combined MLP uses spectral count estimation plus threshold membership and reaches
**ARI 0.872**, **hidden-count accuracy 0.613**, **edge F1 0.871**, and **exact
identity 0.55**, versus the 0134 threshold decoder's 0.776 / 0.287 / 0.740 /
0.263. Correlation-hybrid reaches 0.816 / 0.562 / 0.840 / 0.350; oracle-k reaches
0.874 / 0.625 / 0.874 / 0.562, so the spectral estimate retains most of the
oracle count. All nine gates pass, making the hidden-node task **standard under
this decoder**. **No benchmark freeze.**

## Method

- Same 0134 data: 10 observed nodes; train 2 hidden nodes, validation 3, test 4;
  80/40/80 graphs; disjoint child sets.
- Pair scores from combined logistic/GBDT/MLP + correlation; correlation-only
  baseline.
- Spectral count estimate: 10×10 affinity from pair scores, spectral clustering
  for k = 2–4, choose k by silhouette on the precomputed distance.
- Hybrid membership: for the estimated k, scan pair-score thresholds; choose the
  threshold whose component count is closest to k, breaking ties by highest
  within-group pair-score cohesion.
- Model selection: validation hidden-count accuracy, then exact identity, then
  ARI. This is the count-aware objective; no post-test re-selection.
- Oracle-k hybrid uses the true hidden count as an upper bound.

## Formal results (test)

| Model | Hybrid ARI | Count | Edge F1 | Exact | Threshold count | Threshold exact |
|---|---:|---:|---:|---:|---:|---:|
| correlation | 0.816 | 0.562 | 0.840 | 0.350 | 0.325 | 0.212 |
| combined logistic | 0.858 | 0.637 | 0.871 | 0.500 | 0.350 | 0.312 |
| combined GBDT | 0.826 | 0.500 | 0.822 | 0.412 | 0.312 | 0.263 |
| **combined MLP (selected)** | **0.872** | **0.613** | **0.871** | **0.550** | 0.287 | 0.263 |
| oracle-k MLP | 0.874 | 0.625 | 0.874 | 0.562 | — | — |

The selected model is MLP by validation count/exact/ARI. Correlation-hybrid is
the combined-gain baseline; the selected hybrid gains +0.056 ARI.

## Gates

| Gate | Result |
|---|---|
| H1 hidden count | **pass**, 0.613 ≥ 0.50 |
| H2 identity recovery | **pass**, 0.872 ≥ 0.80 |
| H3 edge F1 | **pass**, 0.871 ≥ 0.75 |
| H4 exact identity | **pass**, 0.550 ≥ 0.40 |
| H5 count gain | **pass**, 0.613 > 0.287 |
| H6 exact gain | **pass**, 0.550 > 0.263 |
| H7 combined gain | **pass**, 0.872 ≥ 0.816 + 0.03 |
| H8 oracle-k retention | **pass**, 0.613 ≥ 0.90 × 0.625 |
| H9 replay/hash | **pass** |

`standard = true`.

## Interpretation

- **Count awareness is the key fix.** The 0134 decoder recovered the partition
  but not the number of hidden nodes; spectral k plus threshold membership lifts
  count accuracy from 0.287 to 0.613 and exact identity from 0.263 to 0.550.
- **Membership quality is preserved.** The hybrid does not pay the spectral
  clustering membership cost (which collapsed ARI/exact in the pilot); it uses
  the spectral estimate only for k.
- **Oracle-k gap is small.** 0.613 vs 0.625 count and 0.550 vs 0.562 exact; the
  spectral estimate retains ~98% of the oracle count on this split.
- **Combined features matter.** Correlation-hybrid is 0.816 ARI; combined MLP
  adds +0.056 and also improves exact identity.
- **Standard under this decoder, not frozen.** The decoder is a method result;
  a benchmark freeze is a separate owner decision. The task remains task-layer
  and uses disjoint child sets only.

## Next

1. Do not freeze automatically; decide separately whether the 0135 standard
   result justifies a new benchmark.
2. Extend to overlapping child sets or a full latent graph as a separate task.
3. Keep the 0134 challenge as the threshold-decoder reference.
4. Do not retune the spectral k range, threshold grid, or selection rule on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/hidden-count/` (ignored)
