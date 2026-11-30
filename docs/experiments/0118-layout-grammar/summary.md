# Experiment 0118 — Splitter/merger layout grammar audit

- **Status:** complete (positive feasibility; no benchmark freeze)
- **Date:** 2026-11-30
- **Type:** content grammar / generative feasibility
- **Task candidate:** `factory.layout.grammar.v1` (task-layer; no world physics yet)
- **Code:** `src/fabline/tasks/layout_grammar.py`,
  `src/fabline/harness/layout_grammar.py`
- **CLI:** `python -m fabline layout-grammar`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** coverage review 0.19.0, experiment 0087

## Result in one paragraph

**The splitter/merger grammar is rich enough for a generative task.** On fresh
seeds, 2,000 layouts per configuration produce **368** unique ingot/14,
**602** gear/16, **1,215** ingot/20, and **1,407** gear/22 layouts. Every
layout is valid; every layout contains at least one split/merge; the budget and
module count are respected; and the generator is deterministic. All six gates
pass. The grammar is a task-layer series-parallel content model, not canonical
world physics; a generative model and benchmark are the next slice.

## Grammar

- Modules: `M` miner, `B` belt, `S` splitter, `J` merger, `F` furnace,
  `A` assembler, `D` depot.
- Layout expression: `Module`, `Series`, `Parallel`.
- Base: `M B F B D` (ingot) or `M B F B A B D` (gear).
- Diamond rewrite: replace a belt with `S -> (B || B) -> J`, preserving flow.
- Extra belts fill the remaining module budget.
- Canonical form sorts parallel children, so symmetric layouts collapse.
- Validity: one miner/depot/furnace, target assembler rule, equal splitter and
  merger counts, budget respected.

## Formal results

Seed start 10,000; 2,000 per configuration.

| Configuration | Unique | Unique ratio | Invalid | Split coverage | Max modules |
|---|---:|---:|---:|---:|---:|
| ingot 14 | 368 | 0.184 | 0 | 1.00 | 14 |
| gear 16 | 602 | 0.301 | 0 | 1.00 | 16 |
| ingot 20 | 1,215 | 0.608 | 0 | 1.00 | 20 |
| gear 22 | 1,407 | 0.704 | 0 | 1.00 | 22 |

## Gates

| Gate | Result |
|---|---|
| H1 grammar richness | **pass**, ≥100 unique each |
| H2 validity | **pass**, 0 invalid |
| H3 split coverage | **pass**, 1.00 |
| H4 budget respect | **pass**, max = budget |
| H5 determinism | **pass** |
| H6 reported | pass |

## Interpretation

- **Content is no longer the blocker.** The old line grammar gave ~25 unique
  sequences; the splitter/merger grammar gives hundreds to over a thousand per
  configuration.
- **This is a task-layer grammar.** Splitter/merger are not `FactoryWorld`
  entities yet; there is no item-flow/throughput simulator in this slice. Do not
  present the audit as a world mechanic or a control benchmark.
- **A generative benchmark is now feasible.** The next slice is a model-facing
  task: generate a layout for target/budget, with validity, target, diversity,
  and novelty metrics. Baselines: random grammar, n-gram/autoregressive model,
  maybe a small graph/VAE model.
- **No benchmark freeze.** A new benchmark version requires the model task,
  task card, and expected summary. The frozen ladder remains unchanged.
- **The pilot held.** Pilot unique counts 394/619/1,247/1,438; formal
  368/602/1,215/1,407.

## Next

1. Do not tune 0118 or add it to a frozen benchmark.
2. Build a layout-generation model task with target/budget conditioning.
3. Add a lightweight flow/throughput simulator if the task needs a functional
   target; otherwise keep validity/diversity/novelty as the first task.
4. Integrate splitter/merger into `FactoryWorld` only as a separate opt-in
   world slice with determinism and frozen-hash tests.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/tasks/layout_grammar.py`,
  `src/fabline/harness/layout_grammar.py`
- Raw results: `results/layout-grammar/` (ignored)
