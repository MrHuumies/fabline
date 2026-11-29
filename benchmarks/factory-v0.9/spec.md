# factory-v0.9 benchmark specification

- **Status:** frozen; spatial-composition tier
- **Version:** 0.9.0
- **Package release:** 0.10.0
- **Date:** 2026-11-29
- **World:** `factory-0.1.0` + opt-in spatial topologies
- **Plan:** `merge-composition-v0.9`
- **Runner:** `python -m fabline benchmark-v09`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.7` and `factory-v0.8` remain immutable

## Purpose

`factory-v0.9` tests **compositional merge generalization with an explicit
bottleneck prior**. Train on straight layouts plus one merge; predict a held-out
merge with a different bottleneck. The task is standard for a queue-aware
calibration and keeps generic grid/graph models as challenge diagnostics.

## Contract

- **Train layouts:** 16×8, 20×12, 24×16 twin straight lines, plus 24×20
  shared-assembler merge (2 miners → 2 furnaces → 1 assembler).
- **Held-out layout:** 24×20 shared-furnace merge (2 miners → 1 furnace → 1
  assembler).
- **Target:** future score over 100 ticks, normalized per miner.
- **Episode:** 500 ticks, 200-tick warmup, 10-tick samples.
- **Features:** layout-summary vector, entity counts/ratios, steady-state
  queueing prediction.
- **Models:** queue-linear calibration, raw queue reference, full-feature
  linear/GBDT/MLP, entity MPNN, padded-grid CNN.
- **Split:** base 800,000–800,027; held-out 820,000–820,009. The design peek
  700k/720k is disjoint.
- **Metric:** relative MAE is the headline. R² is reported but is not the gate:
  the held-out target has low variance (std 2.50), so a small mean bias produces
  a large negative R².

## Gates

| Gate | Threshold |
|---|---|
| H1 base skill | best full-feature base R² ≥0.20 |
| H2 held-out queue-linear | relative MAE ≤0.20 |
| H3 model ordering | queue-linear relative MAE ≤0.5 × best MPNN/CNN |
| H4 no leakage | disjoint layout seeds |
| H5 metrics complete | all models report base/held-out metrics |

## Expected result

Formal block, 2026-11-29:

- queue-linear base R² 0.723; held-out R² −1.100, MAE 2.619, relative MAE
  **0.095**;
- raw queue reference relative MAE 0.131;
- CNN relative MAE 0.367; MPNN relative MAE 1.030;
- all five gates pass.

The expected-summary check is contract-based: it pins the queue/sklearn metrics,
gates, seeds, and label statistics. CNN/MPNN scores are Torch CPU-sensitive and
are recorded in the report but not compared exactly.

## Scope cuts

- No route-control actions or splitter/merger planner.
- No random merge grammar; fixed shared-furnace/shared-assembler templates.
- No belief state, faults, power, or multi-agent coupling.
- No new world physics; the default world hash is unchanged.

## Version history

- 2026-11-29 — merge-composition freeze; queue-aware standard task.
