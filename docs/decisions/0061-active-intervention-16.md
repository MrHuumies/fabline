# ADR 0061 — Sixteen-node active-intervention scale diagnostic

- **Status:** accepted; diagnostic (0146); no benchmark freeze
- **Date:** 2026-12-02
- **Related:** ADR 0051, experiments 0110/0144/0145/0146,
  [task card](../tasks/active-intervention-16.md),
  [coverage map](../coverage-map.md)
- **Predecessor:** `factory-v0.15` remains the frozen 10-node standard

## Context

The 10-node active-intervention task uses an 8-node budget, so random observes
most of the graph and active selection gains only +0.062 AUROC. Learned
acquisition on that task is negative (0144) or ties the heuristic (0145). A
larger graph is the obvious scale test: does active selection matter more when
the budget covers a smaller, but still practical, fraction of nodes?

## Decision

Add `factory.causal.active-intervention-16.v1` as a task-layer **diagnostic**
variant:

- 16 nodes; 120 candidate directed pairs; budget 12 (75% coverage);
- four graph families, new disjoint seeds;
- policy baselines random, active-low, active-high, active-var, oracle-degree;
- gates H1–H8 as in experiment 0146;
- no learned policy in the baseline block.

The result is positive: active-low **0.8161 AUROC / 0.6899 AP** vs random
**0.7788 / 0.6187** and oracle **0.8392 / 0.7256**. The active gain is +0.0373,
smaller than the 10-node +0.062. All gates pass.

## Consequences

- Active selection still helps at 16 nodes, but the gain shrinks with scale and
  coverage ratio.
- Random remains a strong baseline; oracle headroom is only +0.023 over
  active-low.
- The 16-node AUROC is not directly comparable to the 10-node AUROC.
- The variant is not frozen; `factory-v0.15` and the frozen ladder are unchanged.
- A learned acquisition policy at 16 nodes is a new pre-registration.

## Alternatives

- **Freeze the 16-node variant now.** Rejected: no learned baseline and no scope
  review.
- **Use budget 8.** Rejected: the pilot recovered only 0.67–0.72 AUROC and the
  active gain was small; 12 keeps the 75% coverage ratio.
- **Lower H3/H4.** Rejected: the gates pass without lowering.
- **Tune families per policy.** Rejected: task design must be policy-independent.

## Follow-ups

- [ ] Run one learned acquisition/VOI policy at 16 nodes under a new
  pre-registration.
- [ ] Decide separately whether the 16-node variant should become a benchmark.
- [ ] Keep `factory-v0.15` frozen.
