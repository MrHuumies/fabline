# Experiment 0138 — Oracle DAG residualization for overlapping hidden children

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** causal / upper-bound residualization audit
- **Task:** `factory.causal.hidden-overlap.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_residual.py`
- **CLI:** `python -m fabline hidden-residual`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0058, experiments 0136–0137

## Question

Was the 0137 factor failure caused by observed-DAG propagation rather than the
hidden structure? Subtract the true deterministic intervention propagation, then
factor-analyze the remaining hidden offsets. This is an oracle upper bound, not
a deployable method.

## Data

- Same 0136 data: 10 observed nodes; train 2 hidden nodes, validation 3, test 4.
- Child sets 2–4; overlap rate ~0.70; 80/40/80 graphs.
- Residual: `raw - severity`, where `severity` is the true deterministic
  propagation of the intervention through the observed DAG.
- Hidden offsets + noise remain.

## Methods

- PCA, factor analysis, and NMF on the residual.
- Oracle-k and estimated-k (PCA eigengap).
- Threshold selected on validation edge F1.
- Raw correlation clique decoder as the baseline.
- Metrics: hidden→observed edge F1, exact bipartite, hidden-count accuracy.

## Pilot

The 80/40/80 design check (same block, deterministic formal rerun) gave:

| Method | Oracle F1 | Oracle exact | Oracle count | Est-k F1 | Est-k exact | Est-k count |
|---|---:|---:|---:|---:|---:|---:|
| PCA | 0.732 | 0.013 | 0.938 | 0.496 | 0.000 | 0.075 |
| factor analysis | 0.587 | 0.000 | 0.275 | 0.485 | 0.000 | 0.075 |
| NMF | 0.789 | 0.037 | 0.750 | 0.525 | 0.050 | 0.062 |
| clique | 0.738 | 0.000 | 0.037 | — | — | — |

## Gates

| Gate | Threshold |
|---|---|
| H1 data valid | 280 graphs; overlap ≥0.50 |
| H2 oracle residual F1 | best oracle residual edge F1 ≥0.75 |
| H3 estimated residual F1 | best estimated-k edge F1 ≥0.50 |
| H4 residual beats clique | best oracle residual F1 > clique F1 |
| H5 estimated count | best estimated-k count accuracy ≥0.30 |
| H6 exact residual | best oracle exact bipartite ≥0.10 |
| H7 replay/hash | digest and frozen world hash match |

## Freeze rule

- All gates pass: report a positive **oracle upper bound**; no freeze.
- H2/H4 fail: residualization does not help; close the overlap line.
- H3/H5/H6 fail: edge signal exists but count/exact do not; report a mixed
  challenge.
- H1/H7 fail: audit/contract issue.
- Do not lower gates or tune thresholds/k on test.

## Analysis

- Report oracle and estimated results separately.
- State that the method uses the generator's true severity and is not
  deployable.
- Report count/exact failures directly.
- Positive/negative results go first.

## Do not

- Claim this is a learned residualizer or a full latent-graph method.
- Tune factor rotations, k range, thresholds, or NMF settings on test.
- Freeze a benchmark.
- Retune 0134–0137.
