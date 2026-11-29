# Experiment 0103 — Queue-aware merge composition

- **Status:** preregistered
- **Date:** 2026-11-29
- **Type:** spatial method experiment; not a benchmark freeze
- **Task candidate:** `factory.throughput.merge-composition.v1`
- **Code:** `src/fabline/harness/merge_composition.py`
- **CLI:** `python -m fabline merge-composition`
- **Benchmark:** `factory-v0.7` unchanged; `factory-v0.8` unchanged
- **Related:** experiments 0102, `factory-v0.7` merge challenge

## Question

Can a **queue-aware learned calibration** generalize to a held-out merge
topology when grid/graph models cannot? The merge task in `factory-v0.7` is a
challenge because the shared-furnace bottleneck is unseen and the models predict
the straight-line mean. This experiment trains on straight layouts **plus one
merge** (shared assembler) and tests on a **different merge** (shared furnace).

## Hypotheses

- A queueing feature computed from entity counts and production rates captures
  the held-out bottleneck.
- A one-dimensional linear calibration of that feature, trained on straight +
  shared-assembler layouts, has **relative MAE ≤0.20** on the held-out shared
  furnace.
- The calibrated model's relative MAE is at most **half** the best grid/graph
  model's relative MAE.
- Base skill remains ≥0.20 for the full-feature baseline.
- R² is reported but is not the primary gate: the held-out merge target has low
  variance, so a small mean bias produces a large negative R².

## Environment

- Straight base layouts: 16×8, 20×12, 24×16 twin.
- Training merge: 24×20 shared assembler (2 miners → 2 furnaces → 1 assembler).
- Held-out test merge: 24×20 shared furnace (2 miners → 1 furnace → 1
  assembler).
- Target: future score over 100 ticks, normalized per miner.
- Episode: 500 ticks, 200-tick warmup, 10-tick samples.
- Features:
  - layout-summary vector;
  - entity counts and ratios (miner/furnace/assembler);
  - steady-state queueing prediction.
- Models:
  - queue-linear: one-dimensional linear calibration on the queueing feature;
  - full-feature linear / GBDT / MLP;
  - entity MPNN;
  - padded-grid CNN;
  - raw queueing reference (scripted).

## Seeds

- Design peek (used to choose the queue feature): 700,000–700,027 base;
  720,000–720,009 held-out merge.
- Formal block: 800,000–800,027 base; 820,000–820,009 held-out merge.
  The formal block is disjoint from all earlier spatial blocks.

## Gates

| Gate | Threshold |
|---|---|
| H1 base skill | best full-feature base R² ≥0.20 |
| H2 held-out queue-linear | relative MAE ≤0.20 |
| H3 model ordering | queue-linear relative MAE ≤0.5 × best MPNN/CNN relative MAE |
| H4 no leakage | disjoint layout seeds |
| H5 metrics complete | all models report base/shift metrics |

## Freeze rule

- If H1–H5 pass, report a **positive method result** and recommend a new spatial
  benchmark version with a relative-MAE gate for merge composition. Do not modify
  frozen `factory-v0.7`.
- If H2/H3 fail, report a negative method result; the merge challenge remains.
- No post-hoc tuning of the feature set, seeds, merge layouts, or gates after the
  formal block.

## Analysis

- Report base R², held-out MAE, relative MAE, and R² for every model.
- Explain the low-variance R² pathology; use MAE/relative MAE as the headline.
- Report the queueing reference separately from the learned calibration.
- Negative results go first.
