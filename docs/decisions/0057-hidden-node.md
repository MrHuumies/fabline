# ADR 0057 — Hidden-node identity recovery task

- **Status:** accepted; frozen standard in `factory-v0.19` under the 0135 count-aware decoder; 0134 threshold decoder remains a challenge
- **Date:** 2026-12-01
- **Related:** ADR 0054 (latent cluster), experiment 0134,
  [coverage map](../coverage-map.md),
  [task card](../tasks/hidden-node.md)
- **Predecessor:** `factory-v0.18` and earlier benchmarks remain immutable

## Context

`factory-v0.18` recovers two fixed latent clusters of three observed children.
The coverage map still lists **hidden-node identity recovery** as the strongest
remaining causal gap: unknown hidden count, child sets, and hidden-to-observed
edges, not only pair-level or fixed-cluster structure.

A pilot showed the task is feasible: correlation plus intervention features can
recover a partition, but the hidden count and exact identity are much harder.

## Decision

Accept `factory.causal.hidden-node.v1` as a task-layer causal task:

- 10 observed nodes; disjoint hidden child sets.
- Train hidden count 2, validation 3, test 4.
- Pair features + absolute correlation; logistic/GBDT/MLP baselines.
- Threshold decoder over pair scores; validation-selected threshold.
- Metrics: ARI, hidden-count accuracy, edge F1, exact identity, pair AP.
- Gates H1–H9 as in experiment 0134.

The 0134 threshold decoder is a **challenge**: ARI 0.756, edge F1 0.738, exact
0.263, but hidden count 0.313 and combined gain +0.015. Experiment 0135 adds a
count-aware decoder (spectral k estimate + threshold membership) and reaches ARI
0.872, count 0.613, edge F1 0.871, exact 0.550; all nine 0135 gates pass. The
task is **standard under the 0135 decoder**, but no benchmark is frozen.

## Consequences

- The causal coverage now includes unknown-count hidden-node identity, not only
  fixed clusters.
- The 0134 hidden-count/exact-identity gap is explicit; the 0135 count-aware
  decoder resolves it on the current split.
- Correlation is strong; combined features add a modest gain that becomes
  significant under the count-aware decoder.
- The standard result is decoder-specific; a benchmark freeze is a separate
  decision.
- Overlapping child sets, hidden-hidden edges, and full latent-graph recovery
  remain separate tasks.
- The task layer is not canonical world state.
- `factory-v0.18` and earlier remain unchanged; `factory-v0.19` is the new frozen benchmark.

## Alternatives

- **Keep latent-cluster as the endpoint.** Rejected: it leaves the unknown-count
  identity gap unmeasured.
- **Lower H2/H4 to declare standard.** Rejected: gates are fixed; the result is
  a challenge.
- **Add overlapping children or hidden-hidden edges immediately.** Rejected:
  larger scope; disjoint identity recovery comes first.
- **Freeze a new benchmark now.** Rejected: challenge result and no owner
  decision.

## Follow-ups

- [x] Improve hidden-count estimation (0135 count-aware decoder): standard
  under the new decoder.
- [ ] Add overlapping child sets or hidden-hidden edges as a separate task.
- [x] Freeze `factory-v0.19` on the 0135 standard result.
- [ ] Keep the 0134 challenge and do not retune it.
- [ ] Keep the frozen ladder unchanged.
