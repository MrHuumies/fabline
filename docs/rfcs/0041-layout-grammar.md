# RFC 0041 — Splitter/merger layout grammar

- **Status:** accepted; task-layer feasibility positive (0118)
- **Author:** FABLINE
- **Date:** 2026-11-30
- **Related:** [coverage map](../coverage-map.md),
  [0.19.0 review](../coverage-review-0.19.0.md), ADR 0055,
  [layout grammar task](../tasks/layout-grammar.md), experiment 0118
- **Predecessor:** generative audit 0087 was negative on ~7 line sequences

## Summary

Add a **task-layer series-parallel layout grammar** with splitter/merger
diamonds. A layout is an expression of modules (`M/B/S/J/F/A/D`) composed with
`Series` and `Parallel`. A diamond rewrite replaces a belt with
`S -> (B || B) -> J`, preserving item flow.

This is the first content slice for generative coverage. It does not add
splitter/merger entities to `FactoryWorld` and has no throughput simulator yet.

## Why

The current line grammar has only ~25 unique sequences; generative coverage was
blocked by content. The splitter/merger grammar gives hundreds to over a
thousand unique valid layouts per configuration. That is enough to support a
model-facing layout-generation task.

## Scope

- Task-layer modules and expressions; no canonical world state change.
- Diamond and extra-belt rewrites; target ingot/gear; module budget.
- Canonical form sorts parallel children.
- Validity: one miner/depot/furnace, target assembler rule, equal splitter and
  merger counts, budget respected.
- Deterministic seeded generation.

## Non-goals

- Splitter/merger item flow in `FactoryWorld`.
- Throughput/backpressure simulation.
- A generative model or frozen benchmark in this slice.
- Changing any frozen benchmark.

## Follow-ups

- [ ] Build a layout-generation model task with validity/target/diversity.
- [ ] Add a lightweight flow/throughput simulator if a functional target is
  needed.
- [ ] Opt-in world entities are a separate RFC/ADR.
