# Task card — merge-topology throughput

- **Task ID:** `factory.throughput.merge-topology.v1`
- **Version:** 0.1.0
- **Status:** frozen in `factory-v0.7`; **challenge**
- **World:** `factory-0.1.0` + opt-in spatial topologies
- **Owner:** FABLINE
- **Date:** 2026-11-29
- **RFC:** [`0033-0.8.0-spatial-grammar.md`](../rfcs/0033-0.8.0-spatial-grammar.md)
- **ADR:** [`0044-0.8.0-scope.md`](../decisions/0044-0.8.0-scope.md)
- **Experiment:** [`0102`](../experiments/0102-spatial-v07/summary.md)
- **Benchmark:** [`factory-v0.7`](../../benchmarks/factory-v0.7/card.md)

## Phenomenon

Train on straight production lines; predict future per-miner throughput on
unseen **merge topologies**:

- **shared furnace:** two miners feed one furnace from north/south; one
  assembler and one depot;
- **shared assembler:** two miner→furnace branches feed one assembler from
  west/south; one depot.

The merge changes the bottleneck graph. The target is per-miner throughput, so
the merge penalty is visible. The task tests whether a model can infer a new
bottleneck rather than reuse the straight-line mean.

## Contract

- **Base layouts:** 16×8, 20×12, 24×16 twin; straight lines.
- **Shift layouts:** 24×20 shared-furnace and shared-assembler merges.
- **Target:** future depot score over 100 ticks, normalized per miner.
- **Episode:** 500 ticks, 200-tick warmup, 10-tick samples.
- **Observation:** padded grid (CNN), entity graph (MPNN), layout-summary
  vector (tabular).
- **Split:** base train 600,000–600,015; val 600,016–600,021; test
  600,022–600,027; merge shifts 610,000 and 620,000 ×10. Layout seeds are
  disjoint.
- **Determinism:** seeded generator; the merge paths are deterministic.

## Baselines

| Baseline | Rule |
|---|---|
| CNN | padded grid, 50 epochs, hidden 32 |
| Entity MPNN | padded entity graph, 50 epochs, hidden 32 |
| Linear / GBDT / MLP | layout-summary vector |
| Queueing reference | steady-state throughput from entity counts |

The queueing reference is scripted, not learned. The true-simulator label is the
exact upper bound.

## Gates

| Gate | Threshold | Result (0102) |
|---|---|---|
| H1 base skill | MPNN R² ≥0.20 | pass, 1.000 |
| H2 topology gap | mean MPNN gap ≥0.10 | pass, 87.5 |
| H3 leakage | disjoint seeds | pass |
| H4 queue reference | relative MAE ≤0.20 both shifts | pass, max 0.131 |
| H5 metrics | all models complete | pass |
| Learned skill | best learned mean shift R² | **−86.5** → challenge |

## Result (0102)

| Model | Base R² | Shared furnace R² | Shared assembler R² |
|---|---:|---:|---:|
| CNN | 0.973 | −120.6 | −100.4 |
| Entity MPNN | 1.000 | −116.1 | −56.8 |
| Best tabular | — | — | −89.1 mean |
| Queue reference | — | relative MAE 0.131 | relative MAE 0.080 |

The negative R² is a low-variance-target effect plus a large mean bias: the
models predict the straight-line per-miner throughput, not the merge bottleneck.
Frozen as a **challenge**; the learned gate is not lowered.

## Caveats

- The merge target has low variance; R² is severe. MAE and relative MAE are
  reported alongside.
- The queueing reference ignores transients; it is a headroom check.
- The MPNN is mean-aggregation; a sum/count-aware relational model is the next
  method question.
- The merge topologies are fixed templates; no random graph grammar yet.
- This task does not mix belief state or faults.

## Changelog

- 2026-11-29 — task card created; frozen in `factory-v0.7` as a challenge.
