# factory-v0.7 benchmark specification

- **Status:** frozen; spatial tier
- **Version:** 0.7.0
- **Package release:** 0.9.0
- **Date:** 2026-11-29
- **World:** `factory-0.1.0` + opt-in spatial topologies
- **Plan:** `spatial-v0.7`
- **Runner:** `python -m fabline spatial-v07`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.8` remains immutable

## Purpose

`factory-v0.7` tests whether spatial/relational models generalize to **unseen
path geometry** and **unseen production topology**. It replaces the 0099
large/random shifts, which kept the same straight-line graph and therefore did
not create a real OOD gap.

The benchmark has two independent tasks:

- **path-shift** (standard): same production graph, new geometry;
- **merge-topology** (challenge): new bottleneck graph.

The spatial tier does not include belief state and does not mix with
`factory-v0.8`.

## Shared base layouts

- 16×8 gear line: one straight miner → belt → furnace → belt → assembler →
  belt → depot.
- 20×12 gear line: same straight line at a larger scale.
- 24×16 random twin: two independent straight lines with random offsets.

Target: future score over 100 ticks, normalized per miner. Episode: 500 ticks,
200-tick warmup, 10-tick samples.

## Task 1 — path shift

- **Task ID:** `factory.throughput.path-shift.v1`
- **Kind:** regression / geometry generalization
- **Shift layouts:**
  - 24×20 **bend**: miner → north → corner → east → furnace → assembler →
    depot;
  - 24×20 **wall gap**: the same bent path through a vertical rock wall with one
    gap.
- **Models:** CNN (padded grid), entity MPNN, linear/GBDT/MLP (layout summary).
- **Gates:**
  - H1 CNN base R² ≥0.20;
  - H2 mean CNN gap over bend and wall ≥0.10;
  - H3 mean MPNN shift R² ≥0.90;
  - H4 MPNN shift R² ≥ CNN shift R² +0.10;
  - H5 no seed leakage;
  - H6 metrics complete.

## Task 2 — merge topology

- **Task ID:** `factory.throughput.merge-topology.v1`
- **Kind:** regression / compositional topology
- **Shift layouts:**
  - 24×20 **shared furnace**: two miners feed one furnace from north/south; one
    assembler and one depot;
  - 24×20 **shared assembler**: two miner→furnace branches feed one assembler
    from west/south; one depot.
- **Models:** CNN, entity MPNN, linear/GBDT/MLP, steady-state queueing reference.
- **Gates:**
  - H1 MPNN base R² ≥0.20;
  - H2 mean MPNN topology gap ≥0.10;
  - H3 no seed leakage;
  - H4 queue reference relative MAE ≤0.20 on both merge shifts;
  - H5 metrics complete.
- **Challenge rule:** if H1–H5 pass but the best learned mean shift R² is
  <0.50, freeze as a challenge. Do not lower the learned gate.

## Seeds and budgets

- Base train 600,000–600,015; validation 600,016–600,021; test 600,022–600,027.
- Path shifts: 630,000 and 640,000, 10 layouts each.
- Merge shifts: 610,000 and 620,000, 10 layouts each.
- CNN and MPNN: 50 epochs, hidden 32, fixed seed 0.
- Tabular: linear, GBDT, MLP on the layout-summary vector.
- Queueing reference: no training; steady-state rates from entity counts.

The pilot block used 500,000/510,000/520,000/530,000/540,000 and is disjoint from
the formal block.

## Expected result

Formal block, 2026-11-29:

- Path shift: CNN base 0.973, bend 0.830, wall 0.835, mean gap 0.140; MPNN base
  1.000, bend 0.987, wall 0.989, mean retention 0.988. Standard.
- Merge topology: CNN base 0.973, merge furnace −120.6, merge assembler −100.4;
  MPNN base 1.000, merge furnace −116.1, merge assembler −56.8; best learned
  mean −86.5; queue reference max relative MAE 0.131. Challenge.

The expected-summary check reports zero mismatches.

The check is contract-based: it pins the gates, dataset/seed counts, and the
deterministic queueing reference. Torch CNN/MPNN scores vary across CPU kernels
even at a fixed version and seed, so they are recorded in the report rather than
compared exactly.

## Scope cuts

- No route-control action task; path and merge are regression tasks.
- No splitter entity, no variable belt routing policy, no MCTS/OR planner.
- No layout split beyond the fixed base/shift seed blocks.
- No belief state, faults, power, or multi-agent coupling.
- No deep RL or generative layout task.

## Version history

- 2026-11-29 — spatial freeze: path-shift standard, merge-topology challenge.
