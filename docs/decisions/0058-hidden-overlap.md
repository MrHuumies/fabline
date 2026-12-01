# ADR 0058 — Overlapping hidden-children task

- **Status:** accepted; challenge (0136); low-rank factor decoder negative (0137); no benchmark freeze
- **Date:** 2026-12-01
- **Related:** ADR 0057, experiments 0134–0136,
  [coverage map](../coverage-map.md),
  [task card](../tasks/hidden-overlap.md)
- **Predecessor:** `factory-v0.19` remains the latest frozen benchmark

## Context

`factory-v0.19` freezes disjoint hidden-node identity recovery. The coverage map
still lists overlapping children and a full latent graph as open. Real latent
structure can share observed children, so a partition decoder is insufficient.

A pilot showed edge-level co-membership is recoverable, but exact hidden identity
is not: maximal cliques over/under-segment the overlapping sets.

## Decision

Accept `factory.causal.hidden-overlap.v1` as a task-layer causal **challenge**:

- 10 observed nodes; hidden count 2/3/4 by split;
- child sets of size 2–4, allowed to overlap;
- pair co-membership label; maximal-clique decoder;
- metrics: edge F1, hidden count, exact bipartite, pair AP;
- gates H1–H7 as in experiment 0136.

The formal result is a challenge: edge F1 **0.716**, pair AP **0.650**, hidden
count **0.200**, exact bipartite **0.000**. H4/H5 fail; gates are not lowered.
Experiment 0137 tests PCA/factor analysis/NMF on the response matrix; oracle-k
edge F1 is 0.537–0.563 and estimated-k is 0.378–0.415, both below the clique
baseline 0.738. The low-rank factor line is closed.

## Consequences

- Overlapping hidden children are now measured, not assumed away.
- Edge-level recovery is separable from identity recovery: edge F1 0.716 with
  exact 0.000.
- The clique decoder is not enough for overlapping sets.
- Full latent graphs with hidden-hidden edges remain a separate task.
- `factory-v0.19` and earlier are unchanged.

## Alternatives

- **Keep disjoint hidden-node only.** Rejected: overlaps are a real latent
  structure and a distinct failure mode.
- **Lower H4/H5 to declare standard.** Rejected: exact recovery is zero.
- **Add hidden-hidden edges immediately.** Rejected: overlapping children come
  first; full latent graph is larger.

## Follow-ups

- [x] Try factor analysis/NMF (0137): negative; close the low-rank line.
- [ ] Try observed-DAG residualization or a count-aware bipartite/graph model.
- [ ] Add hidden-hidden edges/full latent graph as a separate task.
- [ ] Keep 0136 as a challenge; do not retune it.
- [ ] Keep `factory-v0.19` and earlier frozen.
