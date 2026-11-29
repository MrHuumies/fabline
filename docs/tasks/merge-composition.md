# Task card — queue-aware merge composition

- **Task ID:** `factory.throughput.merge-composition.v1`
- **Version:** 0.1.0-draft
- **Status:** frozen in `factory-v0.9`; **standard queue-aware task**
- **World:** `factory-0.1.0` + opt-in spatial topologies
- **Owner:** FABLINE
- **Date:** 2026-11-29
- **RFC:** [`0033-0.8.0-spatial-grammar.md`](../rfcs/0033-0.8.0-spatial-grammar.md)
- **ADR:** [`0044-0.8.0-scope.md`](../decisions/0044-0.8.0-scope.md)
- **Experiment:** [`0103`](../experiments/0103-merge-composition/summary.md)
- **Benchmark:** [`factory-v0.9`](../../benchmarks/factory-v0.9/card.md)

## Phenomenon

Train on straight layouts plus one merge topology; predict future per-miner
throughput on a **held-out merge** with a different bottleneck. The task tests
whether a model can carry a bottleneck/queue prior to an unseen production
graph, rather than reusing the straight-line mean.

## Contract

- **Train layouts:** 16×8, 20×12, 24×16 twin straight lines, plus 24×20
  shared-assembler merge (2 miners → 2 furnaces → 1 assembler).
- **Held-out layout:** 24×20 shared-furnace merge (2 miners → 1 furnace → 1
  assembler).
- **Target:** future score over 100 ticks, normalized per miner.
- **Episode:** 500 ticks, 200-tick warmup, 10-tick samples.
- **Features:** layout-summary vector, entity counts/ratios, and a steady-state
  queueing prediction.
- **Models:** queue-linear calibration, raw queue reference, full-feature
  linear/GBDT/MLP, entity MPNN, padded-grid CNN.
- **Split:** base 800,000–800,027; held-out 820,000–820,009. The design peek
  700k/720k is disjoint.

## Baselines

| Baseline | Rule |
|---|---|
| queue-linear | linear calibration on the queue feature |
| queue reference | raw steady-state throughput |
| linear / GBDT / MLP | full topology features |
| entity MPNN | padded entity graph |
| CNN | padded grid |

## Gates

| Gate | Threshold | Result (0103) |
|---|---|---|
| H1 base skill | best full-feature R² ≥0.20 | pass |
| H2 held-out queue-linear | relative MAE ≤0.20 | **pass**, 0.095 |
| H3 model ordering | queue-linear ≤0.5 × best MPNN/CNN | **pass** |
| H4 leakage | disjoint seeds | pass |
| H5 metrics | all models complete | pass |

## Result (0103)

| Model | Held-out R² | Held-out MAE | Relative MAE |
|---|---:|---:|---:|
| queue-linear | −1.100 | 2.619 | **0.095** |
| raw queue reference | −2.114 | 3.631 | 0.131 |
| CNN | −16.526 | 10.142 | 0.367 |
| entity MPNN | −130.575 | 28.438 | 1.030 |

The held-out label mean/std is 27.62 / 2.50; R² is negative because the target
variance is small. Relative MAE is the meaningful metric.

## Freeze decision

`factory-v0.9` freezes this task as **standard** for the queue-aware baseline:
the queue-linear calibration passes H1–H5 and the generic CNN/MPNN are retained
as challenge diagnostics. The expected check pins the queue/sklearn metrics and
gates; Torch scores are recorded but not compared exactly.

## Caveats

- The queue feature is a hand-crafted bottleneck prior, not a generic learned
  representation.
- The generic grid/graph models are diagnostics, not the headline baseline.
- The held-out merge is a fixed template; no random merge grammar yet.
- Do not change frozen `factory-v0.7` or `factory-v0.9`; a new version is
  required for a different split or gate.

## Changelog

- 2026-11-29 — task card created; 0103 positive method result.
- 2026-11-29 — frozen in `factory-v0.9` as a standard queue-aware task.
