# ADR 0057 — Hidden-node identity recovery task

- **Status:** accepted; challenge (0134); no benchmark freeze
- **Date:** 2026-12-01
- **Related:** ADR 0054 (latent cluster), experiment 0134,
  [coverage map](../coverage-map.md),
  [task card](../tasks/hidden-node.md)
- **Predecessor:** `factory-v0.18` remains the latest frozen benchmark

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

The result is a **challenge**: ARI 0.756, edge F1 0.738, exact 0.263, but hidden
count 0.313 and combined gain +0.015 (below +0.03). No gate is lowered and no
benchmark is frozen.

## Consequences

- The causal coverage now includes unknown-count hidden-node identity, not only
  fixed clusters.
- The hidden-count and exact-identity gaps are explicit.
- Correlation remains the dominant signal; intervention-only pair features are
  weak.
- Overlapping child sets, hidden-hidden edges, and full latent-graph recovery
  remain separate tasks.
- The task layer is not canonical world state.
- `factory-v0.18` and the frozen ladder are unchanged.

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

- [ ] Improve hidden-count estimation (eigengap, count head, or model selection)
  in a new pre-registration.
- [ ] Add overlapping child sets or hidden-hidden edges as a separate task.
- [ ] Keep the challenge and do not retune 0134.
- [ ] Keep the frozen ladder unchanged.
