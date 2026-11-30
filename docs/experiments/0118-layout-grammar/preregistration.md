# Experiment 0118 — Splitter/merger layout grammar audit

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** content grammar / generative feasibility
- **Task candidate:** `factory.layout.grammar.v1` (task-layer; no world physics yet)
- **Code:** `src/fabline/tasks/layout_grammar.py`,
  `src/fabline/harness/layout_grammar.py`
- **CLI:** `python -m fabline layout-grammar`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** coverage review 0.19.0, experiment 0087 (generative audit)

## Question

Is a **series-parallel splitter/merger layout grammar** rich enough to support a
generative layout task? The current line grammar gives only ~25 unique
sequences; the generative gap is blocked by content. This audit measures unique
layouts, validity, split/merge coverage, budget respect, and determinism.

## Grammar

- A layout is a series-parallel expression of modules:
  `Module(M/B/S/J/F/A/D)`, `Series`, `Parallel`.
- Base lines: `M B F B D` (ingot) or `M B F B A B D` (gear).
- A **diamond rewrite** replaces a belt with:
  `S -> (B || B) -> J`, preserving item flow.
- Extra belts can fill the remaining module budget.
- Canonical form sorts parallel children, so symmetric layouts collapse.
- Validity: one miner/depot/furnace, target assembler rule, equal splitter and
  merger counts, budget respected.

This is a task-layer grammar. It does not add splitter/merger entities to
`FactoryWorld` yet, and it has no throughput simulator. Those are follow-ups.

## Configurations

- ingot budget 14;
- gear budget 16;
- ingot budget 20;
- gear budget 22;
- 2,000 seeded layouts per configuration.

## Gates

| Gate | Threshold |
|---|---|
| H1 grammar richness | ≥100 unique layouts per configuration |
| H2 validity | 0 invalid layouts |
| H3 split coverage | ≥0.50 of layouts contain a split/merge |
| H4 budget respect | max module count ≤ budget |
| H5 determinism | same seed reproduces the canonical layout |
| H6 reported | seeds, configs, counts reported |

## Pilot

Seed start 0, 2,000 per configuration:

| Configuration | Unique | Invalid | Split coverage |
|---|---:|---:|---:|
| ingot 14 | 394 | 0 | 1.00 |
| gear 16 | 619 | 0 | 1.00 |
| ingot 20 | 1,247 | 0 | 1.00 |
| gear 22 | 1,438 | 0 | 1.00 |

All gates pass in the pilot.

## Formal

- Fresh seed start 10000; 2,000 per configuration.
- Same grammar, budgets, and gates.

## Freeze rule

- All gates pass: report a positive feasibility result. The grammar is rich
  enough for a generative benchmark, but no benchmark is frozen here; a model,
  task card, and benchmark version are a follow-up.
- H1 fails: generative coverage is still blocked; do not add a model.
- H2/H3/H4/H5 fail: fix the grammar/validator before any model work.
- Do not tune the grammar to make a model look good.

## Analysis

- Report unique layouts, unique ratio, invalid count, split/merge coverage,
  mean modules, max modules, and determinism per configuration.
- Report the task-layer-only caveat.
- Positive/negative results go first.
