# ADR 0050 — Edge recovery from intervention responses

- **Status:** accepted; standard `factory-v0.14` frozen
- **Date:** 2026-11-29
- **Related:** RFC 0036, experiment 0109,
  [root-cause task](../tasks/root-cause.md),
  [`factory-v0.13`](../../benchmarks/factory-v0.13/card.md)
- **Predecessor:** `factory-v0.13` root-cause diagnosis is frozen and immutable;
  `factory-v0.14` is the next causal version

## Context

The 0108 root-cause task diagnoses a hidden root on a **known** propagation
graph. The causal-coverage gap that remains is learning the graph structure.
A full causal-discovery task with latent confounders and unknown variables is
large; a minimal first slice can hide a directed acyclic graph, sample
interventions, observe all-node responses, and ask for the direct edge set.

The pilot (0109) uses the 0108 topology families with 16 interventions per
graph. It gives correlation AUROC **0.872** and AP **0.781**; the selected
learned model reaches AUROC **0.912**, AP **0.829**, and ECE **0.036**. The
pilot is debugging evidence only; the formal seeds are fresh.

## Decision

Add an **opt-in** task layer, `factory.causal.edge-recovery.v1`:

- 10 nodes; 45 candidate directed pairs `(u, v)` with `u < v`;
- hidden DAG from the 0108 families;
- 16 sampled interventions; all-node noisy response matrix;
- pairwise intervention-response features;
- prior, correlation, logistic, GBDT, and MLP baselines;
- gates H1–H6 as in RFC 0036.

The task layer does not touch `FactoryWorld`, canonical state, the frozen
`factory-v0.1`–`factory-v0.13` benchmarks, or the POMDP/spatial tiers. H6 checks
the default world hash before and after data generation.

## Consequences

- The project gains an edge-recovery diagnostic that is distinct from root-cause
  diagnosis on a known graph.
- The task is direct-edge recovery on a known node set; interventions are
  sampled, not adaptive.
- The correlation baseline is strong; the learned gain is real but not huge.
- The graph families and intervention budget are design choices, not tuned per
  model.
- A standard/challenge/negative label depends on the fresh formal block; H2–H4
  are not lowered.

## Alternatives

- **Full causal discovery with latent confounders.** Rejected for this slice:
  too large for a first pre-registration and not comparable to 0108.
- **Adaptive intervention selection.** Rejected: that is a control/active
  learning task, not edge recovery; a separate follow-up.
- **Use only passive observations.** Rejected: intervention responses are the
  causal signal; passive-only recovery is a different, harder task.
- **Use the 0108 known graph and mask edges.** Rejected: the graph would leak
  through the root-cause features; a separate task layer is cleaner.

## Follow-ups

- [ ] Formal 0109 on fresh seeds.
- [ ] If standard, decide whether a `factory-v0.14` benchmark is justified.
- [ ] Adaptive intervention selection is a new pre-registration.
- [ ] Latent variables and unknown node sets are a new task.
- [ ] Keep the causal, POMDP, spatial, and composition tiers independent.
