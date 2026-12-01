# Experiment 0135 — Count-aware hidden-node decoder

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** causal / decoder method
- **Task:** `factory.causal.hidden-node.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_count.py`
- **CLI:** `python -m fabline hidden-count`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0057, experiment 0134

## Question

Can a count-aware decoder fix the 0134 hidden-count bottleneck? The 0134
threshold decoder recovers the partition but over/under-segments four hidden
nodes (count accuracy 0.313, exact identity 0.263). This experiment uses a
spectral estimate of the hidden count, then selects the pair-score threshold
that yields that many groups.

## Method

- Same data as 0134: 10 observed nodes; train 2 hidden nodes, validation 3,
  test 4; disjoint child sets; 80/40/80 graphs.
- Pair scores from combined logistic/GBDT/MLP with correlation; correlation-only
  baseline.
- **Spectral count estimate:** build a 10×10 affinity from pair scores, run
  spectral clustering for k = 2, 3, 4, choose k by silhouette on the precomputed
  distance.
- **Hybrid membership:** for the estimated k, scan pair-score thresholds; choose
  the threshold whose connected-component count is closest to k, breaking ties
  by the highest within-group pair-score cohesion.
- Threshold decoder from 0134 is the baseline.
- Oracle-k hybrid (uses the true hidden count) is the decoder upper bound.
- Model selection among combined models uses validation **hidden-count
  accuracy**, then exact identity, then ARI. This is the count-aware objective,
  not the 0134 ARI-only selection.
- Metrics: ARI, hidden-count accuracy, edge F1, exact identity, pair AP.

## Pilot (design check)

Test split, hybrid decoder:

| Model | ARI | Count | Edge F1 | Exact |
|---|---:|---:|---:|---:|
| correlation | 0.816 | 0.562 | 0.840 | 0.350 |
| combined logistic | 0.858 | 0.637 | 0.871 | 0.500 |
| combined GBDT | 0.826 | 0.500 | 0.822 | 0.412 |
| combined MLP | **0.872** | **0.613** | **0.871** | **0.550** |
| oracle-k MLP | 0.874 | 0.625 | 0.874 | 0.562 |

Threshold baseline (MLP): ARI 0.776, count 0.287, edge 0.740, exact 0.263.
Validation count/exact/ARI selects MLP.

## Gates

| Gate | Threshold |
|---|---|
| H1 hidden count | selected hybrid count accuracy ≥0.50 |
| H2 identity recovery | selected hybrid ARI ≥0.80 |
| H3 edge F1 | selected hybrid edge F1 ≥0.75 |
| H4 exact identity | selected hybrid exact ≥0.40 |
| H5 count gain | hybrid count > threshold count |
| H6 exact gain | hybrid exact > threshold exact |
| H7 combined gain | selected hybrid ARI ≥ correlation hybrid ARI +0.03 |
| H8 oracle-k retention | hybrid count ≥0.90 × oracle-k count |
| H9 replay/hash | digest and frozen world hash match |

## Freeze rule

- All gates pass: report a positive count-aware decoder and a standard hidden-
  node task under this decoder. Do not freeze automatically; a benchmark freeze
  is a separate owner decision.
- H1/H4 fail: count-aware decoding still does not recover identities; report a
  negative and keep the challenge.
- H5/H6 fail: the gain is not from count awareness; report.
- H7 fails: correlation alone is sufficient; report.
- H8 fails: the spectral estimate loses too much versus oracle k.
- H9 fails: determinism/contract issue.

## Analysis

- Report hybrid vs threshold vs oracle-k for all models.
- Report the count estimate distribution and the oracle-k gap.
- State the selection rule explicitly; do not re-select after test.
- Positive/negative results go first.
- This is a decoder method on the 0134 task, not a new benchmark.

## Do not

- Lower gates or re-select models after test.
- Tune the spectral k range, silhouette metric, threshold grid, or cohesion rule
  on test.
- Freeze a benchmark automatically.
- Retune 0134 or earlier causal tasks.
