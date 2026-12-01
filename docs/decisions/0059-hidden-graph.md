# ADR 0059 — Full latent-graph feasibility audit

- **Status:** accepted; challenge (0140); line closed with orthogonal factor analysis; no benchmark freeze
- **Date:** 2026-12-01
- **Related:** ADR 0058, experiment 0140,
  [coverage map](../coverage-map.md),
  [task card](../tasks/hidden-graph.md)
- **Predecessor:** `factory-v0.19` remains the latest frozen benchmark

## Context

`factory-v0.19` freezes hidden-node identity with disjoint child sets and no
hidden-hidden edges. The remaining causal gap is a full latent graph: hidden
nodes connected to one another as well as to observed children. Hidden-edge
direction is generally not identifiable from observed interventions, so the
audit targets the skeleton.

## Decision

Accept `factory.causal.hidden-graph.v1` as a task-layer **feasibility audit**:

- 10 observed nodes; hidden count 2/3/4 by split;
- disjoint hidden child sets and a hidden tree;
- oracle residualization and oracle hidden count for the factor baseline;
- metrics: hidden→observed F1, hidden skeleton F1, exact combined graph;
- gates H1–H7 as in experiment 0140.

The result is a challenge: oracle hidden-state skeleton F1 **0.745**, factor
hidden→observed F1 **0.622**, but factor hidden skeleton **0.000** and exact
graph **0.000**. H4/H5 fail; gates are not lowered.

## Consequences

- The full-graph line is closed for orthogonal factor analysis on this
  observation contract.
- Child-set recovery and hidden-skeleton recovery are separable: 0.622 vs 0.000.
- Hidden-edge direction is out of scope; only the skeleton is evaluated.
- The factor baseline uses oracle residualization/count, so a deployable method
  would be weaker.
- `factory-v0.19` and earlier are unchanged.

## Alternatives

- **Freeze a full-graph benchmark.** Rejected: exact graph is zero.
- **Lower H4/H5.** Rejected: the skeleton is not recovered.
- **Evaluate direction.** Rejected: not identifiable from observed
  interventions alone.
- **Keep iterating factor thresholds.** Rejected: the failure is representation,
  not thresholding.

## Follow-ups

- [ ] A new pre-registration could test an oblique/structural equation model with
  identifiability constraints or hidden interventions.
- [ ] Move to multi-agent policies or a larger deep-RL budget.
- [ ] Keep 0140 as a challenge; do not retune it.
- [ ] Keep `factory-v0.19` and earlier frozen.
