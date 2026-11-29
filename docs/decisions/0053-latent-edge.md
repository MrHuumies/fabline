# ADR 0053 — Latent-edge recovery task

- **Status:** accepted; standard `factory-v0.17` frozen
- **Date:** 2026-11-29
- **Related:** RFC 0039, experiment 0112,
  [latent-confounder task](../tasks/latent-confounder.md),
  [`factory-v0.16`](../../benchmarks/factory-v0.16/card.md)
- **Predecessor:** `factory-v0.16` latent-confounder robustness is frozen and
  immutable

## Context

The 0111 task asks a model to ignore a confounder when recovering observed
direct edges. The complementary question is whether a model can recover the
confounded pairs themselves. Correlation alone finds them but also fires on
direct edges; intervention features alone miss most of them.

The pilot (0112) gives correlation AUROC **0.911** / AP **0.694**,
intervention-only GBDT **0.886** / **0.462**, and combined GBDT **0.968** /
**0.903**. All candidate gates pass. The pilot is debugging evidence only; the
formal seeds are fresh.

## Decision

Add an **opt-in** task layer, `factory.causal.latent-edge.v1`:

- 10 observed nodes; 45 candidate pairs;
- two hidden confounders with three observed children each;
- 24 interventions; per-intervention N(0, 1) confounder state;
- label is the latent-edge mask (pair shares a confounder);
- prior, correlation, intervention-only, and combined baselines;
- gates H1–H7 as in RFC 0039.

The task layer does not touch `FactoryWorld`, canonical state, the frozen
`factory-v0.1`–`factory-v0.16` benchmarks, or the existing tiers. H7 checks the
default world hash before and after data generation.

## Consequences

- The project gains a latent-structure diagnostic at the pair level.
- The task does not recover hidden node identities or a full latent graph.
- Correlation is a strong but imprecise baseline; the combined model improves
  both AUROC and AP.
- The graph families, confounder count/loadings, budget, and noise are design
  choices, not tuned per model.
- A standard/challenge/negative label depends on the fresh formal block; H2–H5
  are not lowered.

## Alternatives

- **Recover hidden node identities.** Rejected for this slice: latent nodes are
  exchangeable and need a permutation-aware label.
- **Use only correlation.** Rejected: correlation fires on direct edges; the
  combined model is the point.
- **Use only intervention features.** Rejected: they miss most latent edges.
- **Adaptive interventions.** Rejected: 0110 owns that axis.

## Follow-ups

- [ ] Formal 0112 on fresh seeds.
- [ ] If standard, decide whether a `factory-v0.17` benchmark is justified.
- [ ] Full latent-graph recovery is a new task.
- [ ] A learned confounder detector is a method follow-up.
- [ ] Keep the causal, POMDP, spatial, and composition tiers independent.
