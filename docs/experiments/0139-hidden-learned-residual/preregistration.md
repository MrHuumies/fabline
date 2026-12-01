# Experiment 0139 — Learned residualization for overlapping hidden children

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** causal / deployable residualizer audit
- **Task:** `factory.causal.hidden-overlap.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_learned_residual.py`
- **CLI:** `python -m fabline hidden-learned-residual`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0058, experiments 0136–0138

## Question

Can the 0138 oracle residualization be made deployable by estimating the observed
DAG propagation from intervention responses? Stage 1 recovers observed edges;
stage 2 estimates severity from contrast weights; stage 3 factor-analyzes the
residual.

## Data

- Same 0136 data: 10 observed nodes; train 2 hidden nodes, validation 3, test 4.
- Child sets 2–4; overlap 0.70; 80/40/80 graphs; 16 interventions.

## Method

- Observed-edge model: combined logistic/GBDT on pair features + correlation.
  Model selected by validation macro-F1; threshold selected on validation
  macro-F1.
- Estimated weights: `max(0, on_mean - off_mean)` clipped to 1.0.
- Residual: responses minus estimated severity for the known intervention source
  of each row.
- NMF on the residual; estimated k by PCA eigengap; threshold selected on
  validation edge F1.
- Baseline: raw correlation clique.

## Gates

| Gate | Threshold |
|---|---|
| H1 data valid | 280 graphs |
| H2 observed edge F1 | test macro-F1 at threshold ≥0.65 |
| H3 learned residual F1 | ≥0.60 |
| H4 beats clique | > clique edge F1 |
| H5 estimated count | ≥0.30 |
| H6 exact residual | ≥0.10 |
| H7 replay/hash | digest and frozen hash match |

## Freeze rule

- All gates pass: positive deployable residualizer; no automatic freeze.
- H3/H4 fail: learned residualization is worse than the clique baseline; close
  the overlap line.
- H5/H6 fail: edge signal exists but count/exact do not; report a challenge.
- H1/H2/H7 fail: audit/contract issue.
- Do not tune weights, thresholds, or k on test.

## Do not

- Claim oracle residualization is deployable.
- Retune 0136–0138.
- Freeze a benchmark.
