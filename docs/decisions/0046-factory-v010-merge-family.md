# ADR 0046 — `factory-v0.10` generic merge-family bottleneck

- **Status:** accepted; `factory-v0.10` frozen as a standard generic relational
  task
- **Date:** 2026-11-29
- **Related:** RFC 0033, ADR 0044/0045, experiments 0103 and 0104,
  [`factory-v0.10` card](../../benchmarks/factory-v0.10/card.md)
- **Predecessor:** `factory-v0.7`, `factory-v0.8`, and `factory-v0.9` remain
  immutable

## Context

`factory-v0.9` freezes a standard queue-aware merge-composition task. The
queue-linear calibration solves the held-out merge with relative MAE 0.095, but
the queue feature is a hand-crafted bottleneck prior. The main caveat was
whether a generic model can learn the bottleneck without that formula.

Experiment 0104 added a merge family — base straight, shared-assembler 2:2:1,
and shared-furnace 3:1 in training; held-out shared-furnace 2:1 in test — and a
count/sum MPNN with raw counts/ratios, no queue formula. The formal result:

- count/sum MPNN: base R² 0.997; held-out R² 0.489, MAE 1.419, relative MAE
  0.051;
- queue-linear reference: relative MAE 0.089;
- mean MPNN: relative MAE 0.331;
- all six gates pass.

This is compositional interpolation, not zero-shot: the held-out 2:1 ratio lies
between the 1:1 base and the 3:1 training merge.

## Decision

Freeze `factory-v0.10` with one **standard** task,
`factory.throughput.merge-family.v1`:

- train on straight lines + shared-assembler 2:2:1 + shared-furnace 3:1;
- test on held-out shared-furnace 2:1;
- headline baseline: count/sum MPNN with raw counts/ratios, no queue formula;
- mean MPNN is a challenge diagnostic;
- gates: base skill, generic held-out relative MAE ≤0.20, count MPNN ≤0.5 × mean
  MPNN, no queue formula, no leakage, metrics complete;
- expected check is contract-based: gates, seeds/sample counts, and deterministic
  queue/sklearn metrics; Torch scores are recorded but not compared exactly.

The benchmark version is 0.10.0; the package release is 0.11.0. `factory-v0.7`
zero-shot merge remains a challenge and is unchanged.

## Consequences

- The generic relational baseline closes the main caveat of `factory-v0.9`.
- The task distinguishes sum/count aggregation from mean aggregation.
- It is an interpolation task; zero-shot extrapolation is still open.
- The benchmark version and package release differ, as with earlier delayed
  tiers.
- No default world hash changes; the new 3:1 topology is opt-in.

## Alternatives

- **Keep 0104 as a method result only.** Rejected for this release: the result is
  strong enough to bank as a standard task.
- **Replace `factory-v0.9`.** Rejected: frozen benchmark assets are immutable;
  `factory-v0.9` uses a queue prior and a different split.
- **Zero-shot generic model.** Rejected for this benchmark: it remains the
  `factory-v0.7` challenge; a generic model needs the merge family to learn the
  trend.
- **Add route-control now.** Deferred; it is a new mechanic with its own
  pre-registration.

## Follow-ups

- [ ] Zero-shot merge remains the `factory-v0.7` challenge.
- [ ] Random merge grammar and held-out topology ratios.
- [ ] Graph-transformer/DeepSets comparison on the merge family.
- [ ] Route-control spatial second slice.
- [ ] Keep spatial, fault, and composition tiers independent.
