# ADR 0054 — Latent-cluster recovery task

- **Status:** accepted; standard `factory-v0.18` frozen
- **Date:** 2026-11-29
- **Related:** RFC 0040, experiment 0113,
  [latent-edge task](../tasks/latent-edge.md),
  [`factory-v0.17`](../../benchmarks/factory-v0.17/card.md)
- **Predecessor:** `factory-v0.17` latent-edge recovery is frozen and immutable

## Context

The 0112 task recovers pair-level latent edges. The next question is whether a
model can recover the latent groups themselves: identify the six confounded
nodes and partition them into two groups of three. Correlation is a strong
baseline but attaches unconfounded nodes to groups; combined
intervention+correlation features should improve the partition.

The pilot (0113) at 16 interventions gives correlation ARI **0.791**, combined
MLP ARI **0.839**, exact **0.825**, and pair AP **0.925**. All candidate gates
pass. The pilot is debugging evidence only; the formal seeds are fresh.

## Decision

Add an **opt-in** task layer, `factory.causal.latent-cluster.v1`:

- 10 observed nodes; 45 candidate pairs;
- two disjoint hidden confounders, three observed children each;
- 16 interventions; per-intervention N(0, 1) confounder state;
- pair-level same-cluster labels; top-6 decoding;
- ARI and exact two-group recovery;
- prior, correlation, intervention-only, and combined baselines;
- gates H1–H8 as in RFC 0040.

The task layer does not touch `FactoryWorld`, canonical state, the frozen
`factory-v0.1`–`factory-v0.17` benchmarks, or the existing tiers. H8 checks the
default world hash before and after data generation.

## Consequences

- The project gains a cluster-level latent-structure diagnostic.
- The task does not recover hidden node identities or a full latent graph.
- Correlation is a strong baseline; the combined gain is modest.
- The graph families, group sizes, budget, and noise are design choices, not
  tuned per model.
- A standard/challenge/negative label depends on the fresh formal block; H2–H6
  are not lowered.

## Alternatives

- **Use 12 interventions.** Rejected: the pilot ARI gain was too tight at the
  0.70 gate; 16 gives a stable regime.
- **Use three groups of three.** Rejected: exact recovery was too low and the
  task became a challenge for a different reason.
- **Recover hidden node identities.** Rejected: latent nodes are exchangeable
  and need permutation-aware labels.
- **Use only correlation.** Rejected: correlation attaches unconfounded nodes
  and the combined model is the point.

## Follow-ups

- [ ] Formal 0113 on fresh seeds.
- [ ] If standard, decide whether a `factory-v0.18` benchmark is justified.
- [ ] Hidden-node identity recovery is a new task.
- [ ] A learned cluster decoder is a method follow-up.
- [ ] Keep the causal, POMDP, spatial, and composition tiers independent.
