# Task card — splitter/merger layout grammar

- **Task ID:** `factory.layout.grammar.v1`
- **Version:** 0.1.0
- **Status:** task-layer feasibility positive (0118); no benchmark freeze
- **World:** task-layer grammar; default factory world unchanged
- **Owner:** FABLINE
- **Date:** 2026-11-30

## Phenomenon

A layout is a series-parallel graph of production modules. Splitter/merger
diamonds replace belt segments with a branch and rejoin, creating many valid
layouts for a target item and module budget. The task is to generate a valid
layout, not to control a running world.

## Contract

- Modules: `M` miner, `B` belt, `S` splitter, `J` merger, `F` furnace,
  `A` assembler, `D` depot.
- Expressions: `Module`, `Series`, `Parallel`.
- Base: `M B F B D` (ingot) or `M B F B A B D` (gear).
- Diamond rewrite: `B -> S -> (B || B) -> J`, preserving flow.
- Extra belts fill the budget.
- Canonical form sorts parallel children.
- Validity: one miner/depot/furnace; target assembler rule; equal splitter and
  merger counts; budget respected.
- Seeded deterministic generation.

## Metrics

Unique layouts, unique ratio, invalid count, split/merge coverage, mean/max
modules, determinism.

## Baselines

- Random valid grammar (the current generator).
- Token n-gram and GRU token generation are negative (0119/0121).
- Frequency and neural rewrite-action policies are positive but
  non-discriminating (0120/0122).
- The functional follow-up is
  [`factory.layout.conditional.v1`](layout-conditional.md) (0123).

## Gates (feasibility)

| Gate | Threshold |
|---|---|
| H1 grammar richness | ≥100 unique layouts per configuration |
| H2 validity | 0 invalid |
| H3 split coverage | ≥0.50 |
| H4 budget respect | max modules ≤ budget |
| H5 determinism | same seed reproduces |
| H6 reported | counts/configs reported |

## Known pitfalls

- Task-layer grammar only; no `FactoryWorld` splitter/merger entities yet.
- No throughput/backpressure simulator.
- A generative model task is not frozen.
- Do not treat unique counts as a model result.
- The grammar must not be tuned to make a model look good.

## Version

`factory.layout.grammar.v1` / 0.1.0. Not a frozen benchmark.
