# ADR 0045 — `factory-v0.9` queue-aware merge composition

- **Status:** accepted; `factory-v0.9` frozen as a standard queue-aware task
- **Date:** 2026-11-29
- **Related:** RFC 0033, ADR 0044, experiment 0103,
  [`factory-v0.9` card](../../benchmarks/factory-v0.9/card.md)
- **Predecessor:** `factory-v0.7` and `factory-v0.8` remain immutable

## Context

`factory-v0.7` freezes a merge-topology challenge: train on straight layouts,
test on unseen shared-furnace/shared-assembler merges. Generic CNN/MPNN/tabular
models miss the new bottleneck; the best learned mean shift R² is −86.5, while
a scripted queueing reference reaches relative MAE 0.131. That task remains a
challenge with its R² gate.

Experiment 0103 then tested a **compositional** variant: train on straight
layouts plus the shared-assembler merge, test on the held-out shared-furnace
merge, and use a queue-aware feature. A one-dimensional linear calibration of
the queueing feature reaches held-out relative MAE 0.095 (MAE 2.619; label mean
27.62), versus CNN 0.367 and MPNN 1.030. All five preregistered gates pass.

R² is negative on the held-out shift because the target variance is small
(std 2.50); a 2.6-point bias dominates it. Relative MAE is the meaningful
metric for this task.

## Decision

Freeze `factory-v0.9` with one **standard** task,
`factory.throughput.merge-composition.v1`:

- train on straight layouts plus the shared-assembler merge;
- test on the held-out shared-furnace merge;
- register the queue-linear calibration and raw queue reference;
- keep the generic CNN/MPNN as **challenge diagnostics**, not the headline
  baseline;
- use relative MAE ≤0.20 and queue-linear ≤0.5 × best generic model as the
  learned gates;
- expected-summary check pins queue/sklearn metrics and gates; Torch CNN/MPNN
  scores are recorded but not compared exactly.

The benchmark version is 0.9.0; the package release is 0.10.0. The task is a
consolidation of the positive 0103 method result, not a change to `factory-v0.7`.

## Consequences

- The benchmark has a positive standard result and a clear queue-aware prior.
- It does not claim a generic spatial-learning win; the queue feature is
  hand-crafted.
- The generic merge failure remains visible as a challenge diagnostic.
- `factory-v0.7` and `factory-v0.8` remain immutable.
- The benchmark version and package release differ, as with the delayed spatial
  tier.

## Alternatives

- **Change `factory-v0.7` to a relative-MAE gate.** Rejected: frozen benchmark
  assets are immutable; a new version is required.
- **Keep 0103 as a method result only.** Rejected for this release: the result
  is strong enough to bank as a small standard task.
- **Label the task a challenge.** Rejected: the registered queue-linear baseline
  passes the gates; the generic models are diagnostics, not the registered best
  baseline.
- **Add route-control or a random merge grammar.** Deferred; new mechanics need
  their own pre-registration.

## Follow-ups

- [ ] Generic bottleneck learning without a hand-crafted queue feature.
- [ ] Random merge grammar and held-out topology ratios.
- [ ] Route-control spatial second slice.
- [ ] Keep the spatial and fault tiers independent.
