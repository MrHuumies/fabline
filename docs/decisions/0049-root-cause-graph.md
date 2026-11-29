# ADR 0049 — Root-cause diagnosis task

- **Status:** accepted; standard `factory-v0.13` frozen
- **Date:** 2026-11-29
- **Related:** RFC 0035, experiment 0108,
  [causal removal task](../tasks/causal-removal.md),
  [`factory-v0.12`](../../benchmarks/factory-v0.12/card.md)
- **Predecessor:** `factory-v0.12` dynamic order arrivals is frozen and
  immutable; `factory-v0.13` is the next causal version

## Context

The causal-removal task (0079) is task-level: it predicts the effect of removing
one of two entities. It does not test root attribution on a dependency graph or
generalization to unseen topologies. The coverage map lists causal graph
recovery as an open axis.

A full edge-recovery task would require interventions, multiple graphs, and a
link-prediction label. A smaller first slice can isolate the inference question:
a known directed acyclic propagation graph, a hidden root, noisy leaf sensors,
and topology-grouped splits. This tests whether a model uses graph structure to
trace symptoms upstream.

The pilot (0108) uses train families 0/1, validation family 2, and held-out test
family 3. It gives graph MLP top-1 **0.781**, flat MLP **0.300**, prior
**0.181**, and the scripted downstream heuristic **0.431**. The pilot is
debugging evidence only; the formal seeds are fresh.

## Decision

Add an **opt-in** task layer, `factory.fault.root-cause.v1`:

- 10 nodes: 6 candidate roots, 4 leaf sensors;
- seeded DAG with four topology families; train 0/1, val 2, test 3;
- one hidden root; monotone forward propagation with seeded edge weights;
- noisy continuous sensor readings;
- candidate-level root labels; top-1/top-3/MRR, ECE;
- prior, scripted downstream, flat GBDT/MLP, and graph GBDT/MLP baselines;
- gates H1–H6 as in RFC 0035.

The task layer does not touch `FactoryWorld`, canonical state, the frozen
`factory-v0.1`–`factory-v0.12` benchmarks, or the POMDP/spatial tiers. H6 checks
the default world hash before and after data generation.

## Consequences

- The project gains a causal/root-cause diagnostic without new world physics.
- The task is root-cause diagnosis, not full edge recovery; the card says so.
- Graph features are hand-crafted, not an end-to-end GNN. An MPNN is a
  follow-up, not a claim in this slice.
- The topology families and noise level are chosen design parameters, not tuned
  per model.
- A standard/challenge/negative label depends on the fresh formal block; H3 and
  H4 are not lowered.

## Alternatives

- **Full edge recovery first.** Rejected for this slice: it needs interventions
  and a much larger design; root attribution is the minimal causal question.
- **Use only a fixed graph.** Rejected: a flat model can memorize it; topology
  shift is the diagnostic.
- **Use the existing factory fault graph.** Rejected: it is small, fixed, and
  tied to the frozen fault tier; a task-layer graph keeps the tiers independent.
- **Add an end-to-end MPNN immediately.** Rejected: optional Torch would make
  the baseline availability and expected summary fragile; graph features are a
  deterministic first comparison.

## Follow-ups

- [ ] Formal 0108 on fresh seeds.
- [ ] If standard, decide whether a `factory-v0.13` benchmark is justified.
- [ ] Edge recovery from interventions is a new pre-registration.
- [ ] An end-to-end MPNN on the same split is a method follow-up.
- [ ] Keep the causal, POMDP, spatial, and composition tiers independent.
