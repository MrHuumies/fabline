# Experiment 0137 — Factor/NMF hidden-overlap audit

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** causal / latent-factor method audit
- **Task:** `factory.causal.hidden-overlap.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_factor.py`
- **CLI:** `python -m fabline hidden-factor`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0058, experiment 0136

## Question

Can a low-rank factor model recover overlapping hidden identities better than
the 0136 maximal-clique decoder? The hidden confounders induce a low-rank
component in the response matrix; PCA, factor analysis, or NMF might recover
the child sets directly.

## Data

- Same 0136 data: 10 observed nodes; train 2 hidden nodes, validation 3, test 4;
  child sizes 2–4; overlap rate ~0.70.
- 80 train graphs per family, 40 validation, 80 test; seeds 150000/151000,
  152000, 153000; 16 interventions; noise 0.05.
- Input for factor methods: raw 16×10 response matrix per episode.
- Input for the clique baseline: absolute correlation pair scores.

## Methods

- **PCA:** SVD of the centered response matrix; top-k right singular vectors as
  loadings.
- **Factor analysis:** `FactorAnalysis(n_components=k)` on centered responses.
- **NMF:** nonnegative factorization of raw responses.
- **Decoding:** each component becomes a hidden set from loadings whose absolute
  value exceeds a threshold; threshold selected on validation edge F1.
- **Count:** oracle-k uses the true hidden count; estimated-k uses a PCA
  eigengap over k = 2–4.
- **Clique baseline:** 0136 correlation clique decoder; threshold selected on
  validation edge F1.
- Metrics: hidden→observed edge F1, exact bipartite, hidden-count accuracy.

## Pilot (design check)

20/10/20 pilot, oracle k:

| Method | Edge F1 | Exact | Count |
|---|---:|---:|---:|
| PCA | 0.506 | 0.000 | 0.550 |
| factor analysis | 0.486 | 0.000 | 0.350 |
| NMF | 0.563 | 0.000 | 1.000 |
| correlation clique | 0.763 | 0.000 | 0.000 |

Estimated-k factor analysis: F1 0.429, count 0.050. The clique decoder remains
better; NMF's count 1.0 is trivial oracle-k output, not identity recovery.

## Gates

| Gate | Threshold |
|---|---|
| H1 data valid | 280 graphs; k 2/3/4; overlap ≥0.50 |
| H2 oracle-k factor F1 | best oracle-k factor edge F1 ≥0.60 |
| H3 estimated-k factor F1 | best estimated-k factor edge F1 ≥0.50 |
| H4 factor beats clique | best factor F1 > clique F1 |
| H5 estimated-k count | best estimated-k count accuracy ≥0.30 |
| H6 replay/hash | digest and frozen world hash match |
| H7 reported | methods, k mode, thresholds, metrics reported |

## Freeze rule

- All gates pass: report a positive factor baseline; no automatic freeze.
- H2/H3 fail: low-rank factors do not recover overlapping identities; report a
  negative and keep the task a challenge.
- H4 fails: the clique baseline remains better; close the factor line.
- H5 fails: estimated-k factors do not recover the count.
- H1/H6/H7 fail: audit/contract issue.

## Analysis

- Report oracle-k and estimated-k factor results separately.
- Compare each factor method with the clique baseline.
- State that NMF's count is oracle-k trivially if it always emits k components.
- Positive/negative results go first.
- This is a method audit, not a new task.

## Do not

- Tune thresholds, k range, factor rotations, or NMF settings on test.
- Lower gates or freeze a benchmark.
- Claim full latent-graph recovery; hidden-hidden edges are out of scope.
- Retune 0134–0136.
