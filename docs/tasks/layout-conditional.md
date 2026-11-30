# Task card — maximum-throughput conditional layout generation

- **Task ID:** `factory.layout.conditional.v1`
- **Version:** 0.1.0
- **Status:** functional audit positive (0123); neural mixed (0124); structural positive (0125); graph/tree positive (0126); no benchmark freeze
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
- Unique count and unique ratio among successful layouts. The structural audit
  gates diversity on the count, because a higher success rate enlarges the
  ratio's denominator.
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

## Neural conditional policy — 0124

An action MLP trained only on maximum-throughput layouts (same features and
architecture as 0122) was evaluated on fresh seeds:

| Policy | Mean success |
|---|---:|
| frequency | 0.516 |
| neural conditional | 0.535 |
| spine oracle | 1.000 |

The mean gain is **+0.019**, below the pre-registered +0.05 gate. Gear 16
regresses **0.530 → 0.395**, and ingot-14 unique ratio falls **0.110 → 0.075**.
H2/H3/H4 fail; validity, novelty, the oracle ceiling, and reporting pass. The
action-only features do not identify the main-line belts. No benchmark freeze.

## Layout-aware structural policy — 0125

A per-belt policy with depth, parent type, ancestor counts, and belt position
(no explicit spine flag) was trained on maximum-throughput layouts and evaluated
on fresh seeds:

| Policy | Mean success |
|---|---:|
| frequency | 0.546 |
| structural | 0.785 |
| spine-flag control | 0.759 |
| spine oracle | 1.000 |

The structural policy gains **+0.239** over frequency and produces more unique
successful layouts on every configuration (15/10, 16/12, 108/63, 84/69). The
explicit spine flag changes the mean by only 0.026, so the ancestor features
carry the signal. All eight gates pass. Gear 22 remains the hard configuration
(0.605 vs 0.575 frequency). The features are hand-engineered, so this is a
structural baseline, not a graph model; no benchmark freeze.

## Graph/tree policy — 0126

A 3-layer message-passing encoder sees module/composite nodes and parent-child
edges, with no parent-type, ancestor-count, or spine features. On fresh seeds:

| Policy | Mean success |
|---|---:|
| frequency | 0.555 |
| structural | 0.800 |
| graph | 0.8075 |
| spine oracle | 1.000 |

The graph policy matches the structural feature baseline and beats it on gear
22 (**0.805 vs 0.730**) and ingot 20 (**0.905 vs 0.870**). It produces more
unique successes than frequency on every configuration (14/9, 18/11, 116/71,
105/59). All eight gates pass. It is still 0.1925 below the scripted oracle and
the flow model is a task-layer proxy, so there is no benchmark freeze.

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
- The 0124 action MLP is mixed: it improves some configurations but not
  robustly. Do not tune it.
- The 0125 structural policy is positive but uses hand-engineered ancestor
  features; the 0126 graph/tree policy matches it without those features.
- No frozen benchmark. A learned conditional policy must be compared against
  the same oracle before any freeze decision.
- World-level splitter/merger entities are a separate RFC/ADR, not a silent
  extension of this task-layer proxy.
- Do not tune capacities to make a policy win.

## Version

`factory.layout.conditional.v1` / 0.1.0. Not a frozen benchmark.
