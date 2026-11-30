# Task card — maximum-throughput conditional layout generation

- **Task ID:** `factory.layout.conditional.v1`
- **Version:** 0.1.0
- **Status:** functional audit positive (0123); no benchmark freeze
- **World:** task-layer flow proxy; default factory world unchanged
- **Owner:** FABLINE
- **Date:** 2026-11-30

## Phenomenon

Given an item target and module budget, generate a splitter/merger layout that
reaches the maximum output rate of a static series-parallel flow model. A valid
layout is not automatically a high-throughput layout: belt bottlenecks must be
removed with splitter/merger diamonds on the main line.

This is the functional follow-up to the grammar task. It is not
`FactoryWorld` physics and has no item routing, queues, or backpressure.

## Contract

- **Target:** `ingot` or `gear`.
- **Budget:** modules in the layout (14/16/20/22 in 0123).
- **Output:** a layout from `factory.layout.grammar.v1`.
- **Flow model:** `src/fabline/tasks/layout_flow.py`.
  - miner 2.0 ore/tick;
  - belt 1.0 item/tick;
  - splitter/merger 2.0 item/tick;
  - furnace 2.0 ore→ingot/tick;
  - assembler consumes 2 ingot per gear, output cap 1.0 gear/tick;
  - depot 2.0 item/tick.
- **Maximum throughput:** 2.0 ingot/tick, 1.0 gear/tick.
- **Success:** layout throughput equals the maximum within `1e-9`.
- **Determinism:** grammar, flow evaluation, and policies are seeded.

## Data

- Train: 2,000 generated layouts per configuration, seed start 70,000.
- Eval: 200 samples per policy/configuration, seed start 80,000.
- No stored dataset; layouts are generated from the grammar.

## Metrics

- Validity rate.
- Maximum-throughput success rate.
- Unique ratio among successful layouts.
- Novelty of successful layouts against all training layouts.

## Baselines — 0123

| Policy | Ingot 14 | Gear 16 | Ingot 20 | Gear 22 |
|---|---:|---:|---:|---:|
| random grammar success | 0.305 | 0.160 | 0.440 | 0.315 |
| frequency success | 0.500 | 0.455 | 0.630 | 0.490 |
| spine oracle success | 1.000 | 1.000 | 1.000 | 1.000 |
| frequency unique ratio | 0.090 | 0.121 | 0.421 | 0.633 |
| frequency novelty | 0.000 | 0.091 | 0.415 | 0.565 |

The spine oracle replaces the first unparallelized main-line belt with a
diamond. It is a scripted ceiling, not a learned method.

## Gates

| Gate | Threshold | 0123 |
|---|---|---|
| H1 random not solved | ≤0.50 | pass |
| H2 oracle ceiling | ≥0.99 | pass |
| H3 frequency gain | ≥random + 0.10 | pass |
| H4 frequency success | ≥0.45 | pass |
| H5 validity | ≥0.99 | pass |
| H6 reported | configs/ceiling reported | pass |

## Known pitfalls

- Fixed capacities are a proxy; do not call them `FactoryWorld` throughput.
- The spine oracle has a structural advantage and is not a learned baseline.
- Frequency collapses on small budgets; success and diversity are separate
  metrics.
- No frozen benchmark. A learned conditional policy must be compared against
  the same oracle before any freeze decision.
- Do not tune capacities to make a policy win.

## Version

`factory.layout.conditional.v1` / 0.1.0. Not a frozen benchmark.
