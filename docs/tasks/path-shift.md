# Task card — path-shift throughput

- **Task ID:** `factory.throughput.path-shift.v1`
- **Version:** 0.1.0
- **Status:** frozen in `factory-v0.7`; **standard**
- **World:** `factory-0.1.0` + opt-in spatial topologies
- **Owner:** FABLINE
- **Date:** 2026-11-29
- **RFC:** [`0033-0.8.0-spatial-grammar.md`](../rfcs/0033-0.8.0-spatial-grammar.md)
- **ADR:** [`0044-0.8.0-scope.md`](../decisions/0044-0.8.0-scope.md)
- **Experiment:** [`0102`](../experiments/0102-spatial-v07/summary.md)
- **Benchmark:** [`factory-v0.7`](../../benchmarks/factory-v0.7/card.md)

## Phenomenon

Train on straight production lines; predict future per-miner throughput on
unseen **bent** and **wall-gap** layouts. The production graph is the same, but
the spatial path is new. The task tests whether a model uses the production
graph or a local grid pattern.

## Contract

- **Base layouts:** 16×8 gear line, 20×12 gear line, 24×16 random twin. All
  straight east-facing lines.
- **Shift layouts:** 24×20 bend (miner → north → corner → east → furnace →
  assembler → depot) and 24×20 wall-gap (the same path through a vertical rock
  wall with one gap).
- **Target:** future depot score over 100 ticks, normalized per miner.
- **Episode:** 500 ticks, 200-tick warmup, 10-tick samples.
- **Observation:**
  - CNN: padded 24×32 grid with valid mask and layout descriptors;
  - MPNN: padded entity graph (features, mask, push-edge adjacency);
  - tabular: layout-summary vector.
- **Split:** base train 600,000–600,015; val 600,016–600,021; test
  600,022–600,027; shifts 630,000 and 640,000 ×10. Layout seeds are disjoint.
- **Determinism:** seeded generator; wall rocks and path are deterministic.

## Baselines

| Baseline | Rule |
|---|---|
| CNN | padded grid, 50 epochs, hidden 32 |
| Entity MPNN | padded entity graph, 50 epochs, hidden 32 |
| Linear / GBDT / MLP | layout-summary vector |

## Gates

| Gate | Threshold | Result (0102) |
|---|---|---|
| H1 base skill | CNN R² ≥0.20 | pass, 0.973 |
| H2 path gap | mean CNN gap ≥0.10 | **pass**, 0.140 |
| H3 MPNN retention | mean MPNN shift R² ≥0.90 | **pass**, 0.988 |
| H4 model ordering | MPNN ≥ CNN +0.10 | **pass**, 0.988 vs 0.832 |
| H5 leakage | disjoint seeds | pass |
| H6 metrics | all models complete | pass |

## Result (0102)

| Model | Base R² | Bend R² | Wall R² |
|---|---:|---:|---:|
| CNN | 0.973 | 0.830 | 0.835 |
| Entity MPNN | 1.000 | 0.987 | 0.989 |
| Best tabular | — | — | 0.423 mean |

The entity graph model retains performance; the CNN loses a material amount.
Frozen as a standard spatial task.

## Caveats

- This is a geometry shift, not a topology shift; the production graph is
  unchanged.
- The wall gap changes the background and path pattern, not steady-state
  throughput.
- The target is per-miner normalized; raw score would confound scale.
- The MPNN is mean-aggregation; it is not a general relational solution.

## Changelog

- 2026-11-29 — task card created; frozen in `factory-v0.7`.
