# Experiment 0136 — Overlapping hidden children audit

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** causal / latent-structure audit
- **Task:** `factory.causal.hidden-overlap.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_overlap.py`
- **CLI:** `python -m fabline hidden-overlap`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0058, experiments 0134–0135

## Question

What happens when hidden confounders share observed children? The 0134/0135
task uses disjoint child sets; real latent structure can overlap. This audit
tests whether pair scores plus maximal-clique decoding recover the hidden→
observed bipartite graph, the hidden count, or an exact identity.

## Data

- 10 observed nodes; 45 candidate pairs.
- Train families 0/1: 2 hidden nodes; validation 2: 3; test 3: 4.
- Each hidden node has 2–4 observed children; sets may overlap.
- Sets are distinct; union ≤9; no direct observed edge inside any hidden set.
- 16 interventions; loadings 0.6–1.0; hidden state N(0,1); noise N(0,0.05).
- 80 train graphs per family, 40 validation, 80 test; seeds 150000/151000,
  152000, 153000.
- Label: pair shares at least one hidden parent.

## Method

- Pair features from `_pair_features`, optionally plus absolute correlation.
- Correlation-only and combined logistic/GBDT/MLP pair classifiers.
- Decoder: threshold the pair scores, take maximal cliques of size ≥2 as
  predicted hidden sets. Threshold selected on validation edge F1.
- Metrics:
  - pair AUROC/AP/ECE;
  - hidden→observed edge F1 under optimal set matching;
  - hidden-count accuracy;
  - exact bipartite recovery;
  - overlap rate in the data.

## Pilot (design check)

Full-size 80/40/80 pilot:

| Model | Edge F1 | Exact | Count | Pair AP |
|---|---:|---:|---:|---:|
| correlation | 0.761 | 0.000 | 0.000 | 0.501 |
| combined logistic | 0.717 | 0.000 | 0.138 | 0.593 |
| combined GBDT | 0.690 | 0.000 | 0.175 | 0.651 |

Edge F1 is usable; exact identity is zero and count accuracy is low. Overlap
creates ambiguous clique structures that a partition decoder cannot resolve.

## Gates

| Gate | Threshold |
|---|---|
| H1 data valid | k = 2/3/4 by split, overlap rate ≥0.50, no duplicate sets |
| H2 pair AP | selected AP ≥0.55 |
| H3 edge F1 | selected edge F1 ≥0.60 |
| H4 hidden count | count accuracy ≥0.30 |
| H5 exact bipartite | exact ≥0.10 |
| H6 replay/hash | digest and frozen world hash match |
| H7 reported | counts, overlap, and metrics reported |

## Freeze rule

- All gates pass: report a standard overlapping task; no automatic freeze.
- H2/H3 fail: the pair signal is too weak; report a negative.
- H4/H5 fail: report a challenge; do not lower gates or tune the clique decoder
  on test.
- H1/H6/H7 fail: audit/contract issue; fix it.

## Analysis

- Report edge F1, exact, count, and pair AP.
- Report overlap rate and the predicted clique-count distribution.
- State that edge F1 is not exact identity recovery.
- Positive/negative results go first.
- This is a task-layer audit, not canonical world state.

## Do not

- Lower H4/H5 or tune the threshold/clique decoder on test.
- Freeze a benchmark without a separate decision.
- Claim full latent-graph recovery; hidden-hidden edges are out of scope.
- Retune 0134/0135.
