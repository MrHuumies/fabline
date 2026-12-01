# Experiment 0140 — Full latent-graph feasibility audit

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** causal / latent-graph identifiability audit
- **Task:** `factory.causal.hidden-graph.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_graph.py`
- **CLI:** `python -m fabline hidden-graph`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0059, experiments 0136–0139

## Question

Can the hidden skeleton (hidden-hidden tree edges plus hidden→observed child
sets) be recovered from observed interventions when hidden nodes are connected
to one another? Hidden-edge direction is not identifiable from observed
interventions, so only the skeleton is evaluated.

## Data

- 10 observed nodes; hidden count 2/3/4 by split.
- Disjoint child sets of size 2–3; hidden tree; edge weights 0.6–1.0.
- 16 interventions; observed DAG propagation + hidden loadings; noise 0.05.
- 80/40/80 graphs; seeds 180000/181000, 182000, 183000.

## Method

- Oracle residualization: subtract true observed-DAG severity, leaving hidden
  offsets + noise. The factor baseline uses oracle hidden count.
- Oracle hidden skeleton: correlation of true hidden states across interventions,
  threshold selected on validation.
- Factor analysis: `FactorAnalysis(k=true)` on the residual; loadings threshold
  for hidden→observed sets; factor-score correlations for hidden skeleton;
  thresholds selected on validation.
- Match predicted factors to true child sets; evaluate hidden→observed F1,
  hidden skeleton F1, exact combined graph.

## Gates

| Gate | Threshold |
|---|---|
| H1 data valid | 280 graphs |
| H2 oracle skeleton | ≥0.70 |
| H3 hidden→observed | ≥0.60 |
| H4 hidden skeleton | ≥0.40 |
| H5 exact graph | ≥0.10 |
| H6 replay/hash | digest and frozen hash match |
| H7 reported | settings/metrics reported |

## Freeze rule

- All gates pass: report a positive full-graph baseline; no automatic freeze.
- H2 passes and H4/H5 fail: report a challenge; the learned representation, not
  the data, is the bottleneck.
- H2 fails: the data are too noisy; report and stop.
- H1/H6/H7 fail: audit/contract issue.
- Do not tune thresholds/rotations on test.

## Do not

- Evaluate hidden-edge direction; it is not identifiable here.
- Claim oracle residualization is deployable.
- Freeze a benchmark.
- Retune 0136–0139.
