# Task card — overlapping hidden children

- **Task ID:** `factory.causal.hidden-overlap.v1`
- **Version:** 0.1.0
- **Status:** challenge (experiment 0136); no benchmark freeze
- **World:** task-layer causal graph; default factory world unchanged
- **Owner:** FABLINE
- **Date:** 2026-12-01

## Phenomenon

Hidden confounders may share observed children. Unlike the disjoint hidden-node
task, a child can belong to more than one hidden parent, so the target is a
hidden→observed bipartite graph, not a partition. Pair co-membership scores and
maximal-clique decoding recover some edges, but not the hidden identities.

## Contract

- 10 observed nodes; 45 candidate pairs.
- Train families 0/1: 2 hidden nodes; validation 2: 3; test 3: 4.
- Each hidden node has 2–4 observed children; sets may overlap.
- Sets are distinct; union ≤9; no direct observed edge inside any hidden set.
- 16 interventions; loadings 0.6–1.0; hidden state N(0,1); noise N(0,0.05).
- Label: pair shares at least one hidden parent.
- Decoder: threshold pair scores, take maximal cliques of size ≥2 as predicted
  hidden sets; threshold selected on validation edge F1.
- Metrics: pair AUROC/AP/ECE; hidden→observed edge F1 under optimal matching;
  hidden-count accuracy; exact bipartite recovery.
- Split: 80 train graphs per family, 40 val, 80 test; seeds 150000/151000,
  152000, 153000.
- Determinism: same config reproduces the data digest; default world hash
  unchanged.

## Results — 0136

| Model | Edge F1 | Exact | Count | Pair AP |
|---|---:|---:|---:|---:|
| correlation | 0.738 | 0.000 | 0.037 | 0.507 |
| combined logistic | 0.691 | 0.000 | 0.212 | 0.618 |
| combined GBDT | 0.687 | 0.000 | 0.263 | 0.672 |
| combined MLP (selected) | **0.716** | **0.000** | 0.200 | 0.650 |

Overlap rate 0.70; positive pair rate 0.104.

## Gates

| Gate | Threshold | 0136 |
|---|---|---|
| H1 data valid | k 2/3/4, overlap ≥0.50, no duplicate sets | pass, overlap 0.70 |
| H2 pair AP | selected AP ≥0.55 | pass, 0.650 |
| H3 edge F1 | selected edge F1 ≥0.60 | pass, 0.716 |
| H4 hidden count | count accuracy ≥0.30 | fail, 0.200 |
| H5 exact bipartite | exact ≥0.10 | fail, 0.000 |
| H6 replay/hash | digest and hash match | pass |
| H7 reported | counts/metrics reported | pass |

`standard = false`; `challenge = true`.

## Known pitfalls

- Edge F1 is **not** hidden-node identity recovery; exact is zero and count is
  low.
- Maximal cliques over/under-segment overlapping sets; predicted clique count
  averages 5–6 for a true count of 4.
- Overlap makes the pair label ambiguous: a pair can share one or two hidden
  parents, and a partition cannot represent either.
- The decoder threshold is selected on validation edge F1, not exact identity.
- No frozen split, seed, or expected summary.
- Task-layer only; hidden-hidden edges and full latent graphs are out of scope.

## Next

1. Keep the challenge; do not lower H4/H5 or tune the clique decoder on test.
2. A new pre-registration can try factor analysis/NMF on the response covariance,
   a count-aware bipartite decoder, or a different representation.
3. Full latent graphs with hidden-hidden edges are a separate task.
4. Do not freeze without a separate decision.

## Version

`factory.causal.hidden-overlap.v1` / 0.1.0. Not a frozen benchmark.
