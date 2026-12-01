# ADR 0055 — Task-layer splitter/merger layout grammar

- **Status:** accepted; feasibility positive (0118); no benchmark freeze
- **Date:** 2026-11-30
- **Related:** RFC 0041, experiment 0118,
  [0.19.0 coverage review](../coverage-review-0.19.0.md)
- **Predecessor:** `factory-v0.18` and earlier benchmarks remain immutable

## Context

Generative coverage was blocked by content: the line grammar had ~7–25 unique
sequences. A series-parallel splitter/merger grammar can create many more valid
layouts without changing `FactoryWorld` or the frozen ladder.

The pilot/formal audit (0118) gives 368–1,407 unique layouts per configuration,
zero invalid, full split coverage, budget respect, and determinism.

## Decision

Accept a **task-layer** `factory.layout.grammar.v1` grammar:

- modules `M/B/S/J/F/A/D`;
- `Series`/`Parallel` expressions;
- diamond rewrite `B -> S -> (B || B) -> J`;
- extra belts fill the budget;
- canonical form sorts parallel children;
- seeded deterministic generation;
- validation by target, module counts, budget, and splitter/merger balance.

No splitter/merger entities are added to `FactoryWorld` yet. No generative model
or benchmark is frozen. A model-facing task is the next slice.

## Consequences

- Generative coverage is no longer blocked by content.
- The grammar is task-layer only; it is not a control or throughput benchmark.
- A world integration requires a separate opt-in entity design and frozen-hash
  tests.
- No frozen benchmark changes.

## Alternatives

- **Add world entities immediately.** Rejected: larger scope; the grammar
  feasibility comes first.
- **Keep the linear line grammar.** Rejected: too few unique sequences.
- **Freeze a generative benchmark now.** Rejected: no model task or expected
  summary yet.

## Follow-ups

- [ ] Layout-generation model task (validity/target/diversity/novelty).
- [ ] Flow/throughput simulator if needed.
- [ ] Opt-in world entities as a separate slice.
- [ ] Keep the frozen ladder unchanged.
