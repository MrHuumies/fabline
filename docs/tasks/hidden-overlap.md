# Task card — overlapping hidden children

- **Task ID:** `factory.causal.hidden-overlap.v1`
- **Version:** 0.1.0
- **Status:** challenge (0136); factor negative (0137); oracle residualization mixed (0138); learned residualization negative (0139); line closed; no benchmark freeze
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

## Factor/NMF audit — 0137

PCA, factor analysis, and NMF were fitted to the 16×10 response matrix, with
oracle and estimated hidden counts. Oracle-k edge F1 is 0.537–0.563 (clique:
0.738); estimated-k edge F1 is 0.378–0.415 with count 0.025–0.100; exact is
0.000 for all. Low-rank factors do not recover overlapping identities. The
factor line is closed; a structural/bipartite model or observed-DAG
residualization is the next attempt.

## Oracle residualization — 0138

Subtracting the true observed-DAG propagation before factor analysis lifts NMF
oracle-k edge F1 to **0.789** (clique 0.738), but estimated-k F1 is 0.525,
hidden count 0.062, and exact 0.050. H2/H3/H4/H7 pass; H5/H6 fail. This is an
oracle upper bound, not a deployable method. Observed propagation is part of the
factor failure, but count/exact identity is still unsolved.

## Learned residualization — 0139

A GBDT recovers observed edges at macro-F1 0.714, but contrast-weight severity
estimation is too noisy: NMF residual edge F1 is 0.404, count 0.025, exact 0.000
vs clique 0.738/0.037/0.000. H3–H6 fail; H1/H2/H7 pass. The deployable
residualizer line is closed; the overlap task remains a structural challenge.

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
- Low-rank factor/NMF decoding is worse than clique (edge F1 0.54–0.56 vs 0.74);
  do not retune it. Oracle-k factor count is trivial, not identity recovery.
- Oracle residualization improves edge F1 (0.789) but uses the true severity;
  it is not a learned method, and count/exact still fail.
- Learned edge recovery + contrast propagation is much worse (0.404); the
  residualizer line is closed.
- No frozen split, seed, or expected summary.
- Task-layer only; hidden-hidden edges and full latent graphs are out of scope.

## Next

1. Keep the challenge; do not lower H4/H5 or tune the clique decoder on test.
2. The overlap line is closed as a structural challenge; a fundamentally
   different representation or full latent graph is needed.
3. Full latent graphs with hidden-hidden edges are a separate task.
4. Do not freeze without a separate decision.

## Version

`factory.causal.hidden-overlap.v1` / 0.1.0. Not a frozen benchmark.
