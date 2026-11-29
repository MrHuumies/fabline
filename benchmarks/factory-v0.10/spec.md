# factory-v0.10 benchmark specification

- **Status:** frozen; spatial-composition tier
- **Version:** 0.10.0
- **Package release:** 0.11.0
- **Date:** 2026-11-29
- **World:** `factory-0.1.0` + opt-in spatial topologies
- **Plan:** `merge-family-v0.10`
- **Runner:** `python -m fabline benchmark-v10`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.7`, `factory-v0.8`, `factory-v0.9` remain immutable

## Purpose

`factory-v0.10` tests whether a **generic count/sum relational model** learns
the merge bottleneck from a family of merge ratios and interpolates to a
held-out ratio, without the hand-crafted queueing formula used in `factory-v0.9`.

## Contract

- **Train layouts:**
  - 16×8, 20×12, 24×16 twin straight lines;
  - 24×20 shared-assembler merge (2 miners → 2 furnaces → 1 assembler);
  - 24×20 3:1 shared-furnace merge (3 miners → 1 furnace → 1 assembler).
- **Held-out layout:** 24×20 2:1 shared-furnace merge (2 miners → 1 furnace →
  1 assembler).
- **Target:** future score over 100 ticks, normalized per miner.
- **Episode:** 500 ticks, 200-tick warmup, 10-tick samples.
- **Features:** entity graph, raw entity counts/ratios, buffers, edges. The
  analytic queueing prediction is not an input to the generic models.
- **Models:** count/sum MPNN, mean MPNN (diagnostic), full-feature
  linear/GBDT/MLP, queue-linear and raw queue reference.
- **Seeds:** base 1,000,000–1,000,027; shared assembler 1,010,000–1,010,009;
  3:1 merge 1,020,000–1,020,009; held-out 2:1 1,030,000–1,030,009.
- **Metric:** relative MAE is the headline. R² is reported; the held-out shift
  has low variance.

## Gates

| Gate | Threshold |
|---|---|
| H1 base skill | count MPNN base R² ≥0.20 |
| H2 generic held-out | relative MAE ≤0.20 |
| H3 model ordering | count MPNN relative MAE ≤0.5 × mean MPNN |
| H4 no queue formula | generic features exclude the queue prediction |
| H5 no leakage | disjoint layout seeds |
| H6 metrics complete | all models report base/held-out metrics |

## Expected result

Formal block, 2026-11-29:

- count/sum MPNN: base R² 0.997; held-out R² **0.489**, MAE 1.419, relative MAE
  **0.051**;
- queue-linear reference: relative MAE 0.089; raw queue reference 0.131;
- mean MPNN: held-out relative MAE 0.331;
- all six gates pass.

The expected check is contract-based: gates, seeds/sample counts, and the
deterministic queue/sklearn metrics are checked. Torch count/mean scores are
recorded in the report but not compared exactly.

## Scope cuts

- No zero-shot merge; that remains `factory-v0.7`.
- No random merge grammar or route-control actions.
- No belief state, faults, power, or multi-agent coupling.
- No new world physics; the default world hash is unchanged.

## Version history

- 2026-11-29 — merge-family freeze; generic count/sum MPNN standard task.
