# ADR 0052 — Latent-confounder robustness task

- **Status:** accepted; standard `factory-v0.16` frozen
- **Date:** 2026-11-29
- **Related:** RFC 0038, experiment 0111,
  [edge recovery task](../tasks/edge-recovery.md),
  [`factory-v0.15`](../../benchmarks/factory-v0.15/card.md)
- **Predecessor:** `factory-v0.15` active intervention is frozen and immutable

## Context

The 0109/0110 causal tasks assume all relevant variables are observed. A model
that treats correlation as causation will call confounded pairs edges. A hidden
confounder with a per-intervention state can create that trap while leaving the
observed-edge intervention contrast intact.

The pilot (0111) gives a confounder signal of **0.416**, correlation AUROC
**0.502** / AP **0.323**, and selected MLP AUROC **0.793** / AP **0.668** /
ECE **0.059**. The pilot is debugging evidence only; the formal seeds are
fresh.

## Decision

Add an **opt-in** task layer, `factory.causal.latent-confounder.v1`:

- 10 observed nodes; 45 candidate pairs;
- two hidden confounders with three observed children each;
- 24 interventions; per-intervention N(0, 1) confounder state;
- labels are observed direct edges only;
- prior, correlation, logistic, GBDT, and MLP baselines;
- gates H1–H6 as in RFC 0038.

The task layer does not touch `FactoryWorld`, canonical state, the frozen
`factory-v0.1`–`factory-v0.15` benchmarks, or the existing tiers. H6 checks the
default world hash before and after data generation.

## Consequences

- The project gains a latent-confounder diagnostic without new world physics.
- The task is confounder-robust edge recovery, not latent-structure recovery.
- The correlation baseline is deliberately fooled; the intervention models are
  the treatment.
- The graph families, confounder count/loadings, budget, and noise are design
  choices, not tuned per model.
- A standard/challenge/negative label depends on the fresh formal block; H2–H4
  are not lowered.

## Alternatives

- **Recover the hidden confounders as nodes.** Rejected for this slice: that is
  latent-structure recovery, a larger task with a different label.
- **Use a fixed confounder state.** Rejected: a fixed offset is removed by the
  on/off contrast and does not fool raw correlation in the pilot.
- **Use adaptive interventions.** Rejected: 0110 owns that axis; this task uses
  a fixed 24-intervention sample.
- **Use only correlation.** Rejected: the task exists because correlation is not
  enough.

## Follow-ups

- [ ] Formal 0111 on fresh seeds.
- [ ] If standard, decide whether a `factory-v0.16` benchmark is justified.
- [ ] Latent-structure recovery is a new task.
- [ ] A learned confounder detector is a method follow-up.
- [ ] Keep the causal, POMDP, spatial, and composition tiers independent.
