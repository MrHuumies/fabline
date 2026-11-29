# ADR 0051 — Adaptive intervention selection task

- **Status:** accepted; standard `factory-v0.15` frozen
- **Date:** 2026-11-29
- **Related:** RFC 0037, experiment 0110,
  [edge recovery task](../tasks/edge-recovery.md),
  [`factory-v0.14`](../../benchmarks/factory-v0.14/card.md)
- **Predecessor:** `factory-v0.14` edge recovery is frozen and immutable

## Context

The 0109 edge-recovery task samples 16 interventions on a known node set. It
shows that direct edges are recoverable, but it does not test whether the
intervention budget can be spent more intelligently. With 8 of 10 nodes, the
choice of which nodes to intervene on is a real decision.

The pilot (0110) gives random-subset AUROC **0.769**, active-low **0.833**,
active-variance **0.808**, active-uncertainty **0.740**, and oracle-degree
**0.858** at budget 8. All candidate gates pass. The pilot is debugging
evidence only; the formal seeds are fresh.

## Decision

Add an **opt-in** task layer, `factory.causal.active-intervention.v1`:

- 10 nodes; 45 candidate directed pairs;
- hidden DAG from the 0108 families;
- budget 8; sequential selection;
- random, active-low/high/var/uncertainty, and oracle-degree policies;
- logistic edge model per policy;
- gates H1–H7 as in RFC 0037.

The task layer does not touch `FactoryWorld`, canonical state, the frozen
`factory-v0.1`–`factory-v0.14` benchmarks, or the existing tiers. H7 checks the
default world hash before and after data generation.

## Consequences

- The project gains an active-selection diagnostic without new world physics.
- The task is active selection on a known node set; latent variables and
  arbitrary learned acquisition policies are follow-ups.
- Random selection is a strong baseline; the active gain is modest but real in
  the pilot.
- The graph families, budget, and acquisition model are design choices, not
  tuned per policy.
- A standard/challenge/negative label depends on the fresh formal block; H2–H5
  are not lowered.

## Alternatives

- **Use 16 interventions from 0109.** Rejected: every node is covered, so the
  selection question is nearly vacuous.
- **Use a full RL selection policy.** Rejected for this slice: delayed edge
  recovery reward and a small graph make it a separate method experiment.
- **Use latent variables.** Rejected: a different causal task; 0110 assumes all
  nodes are observed.
- **Use only active-low.** Rejected: the variance and uncertainty policies are
  useful controls, even if one wins.

## Follow-ups

- [ ] Formal 0110 on fresh seeds.
- [ ] If standard, decide whether a `factory-v0.15` benchmark is justified.
- [ ] A learned acquisition policy is a method follow-up.
- [ ] Latent-variable discovery is a new task.
- [ ] Keep the causal, POMDP, spatial, and composition tiers independent.
