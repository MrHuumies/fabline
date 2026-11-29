# Experiment 0104 — Generic bottleneck learning on a merge family

- **Status:** preregistered
- **Date:** 2026-11-29
- **Type:** spatial method experiment; generic relational model, no queue formula
- **Task candidate:** `factory.throughput.merge-family.v1`
- **Code:** `src/fabline/harness/merge_family.py`,
  `src/fabline/harness/models/gnn.py`, `src/fabline/worlds/factory/generator.py`
- **CLI:** `python -m fabline merge-family`
- **Benchmark:** `factory-v0.9` unchanged; `factory-v0.7`/`factory-v0.8` unchanged
- **Related:** experiments 0103, `factory-v0.9` merge composition

## Question

Can a **generic count/sum relational model** learn the merge bottleneck from a
family of merge ratios, without the hand-crafted queueing formula, and
generalize to a held-out ratio?

This is the main caveat of `factory-v0.9`: the queue-aware calibration solves
the task, but the queue feature is a hand-crafted prior. This experiment removes
that prior and adds enough merge variation for a generic model to learn the
bottleneck trend.

## Hypotheses

- A sum-aggregation MPNN with raw global counts/ratios (no queue formula) learns
  base throughput and the merge-family trend.
- It reaches **relative MAE ≤0.20** on the held-out 2:1 shared-furnace merge.
- It is at most **half** the relative MAE of the mean-aggregation MPNN.
- The queue-linear reference remains strong; the question is whether the generic
  model closes the gap.

## Environment and split

- **Train layouts:**
  - straight 16×8, 20×12, 24×16 twin;
  - 24×20 shared-assembler merge (2 miners → 2 furnaces → 1 assembler);
  - 24×20 shared-furnace **3:1** merge (3 miners → 1 furnace → 1 assembler).
- **Held-out layout:** 24×20 shared-furnace **2:1** merge (2 miners → 1
  furnace → 1 assembler).
- The held-out ratio is between the 1:1 base and the 3:1 training merge.
- Target: future score over 100 ticks, normalized per miner.
- Episode: 500 ticks, 200-tick warmup, 10-tick samples.

## Models

| Model | Features | Queue formula? |
|---|---|---|
| Count/global MPNN | entity graph + sum aggregation + raw global counts/ratios | **no** |
| Mean MPNN | entity graph | no |
| Full-feature GBDT/MLP | layout summary + raw counts/ratios | **no** |
| Queue-linear | queueing feature + linear calibration | yes (reference) |
| Queue reference | steady-state formula | yes (scripted) |

Raw entity counts, type counts, edges, buffers, and ratios are allowed. The
analytic queueing rate is **not** an input to the generic models.

## Seeds

- Pilot: base 900,000–900,027; shared assembler 910,000–910,009; 3:1 merge
  920,000–920,009; held-out 2:1 930,000–930,009.
- Formal: base 1,000,000–1,000,027; shared assembler 1,010,000–1,010,009;
  3:1 merge 1,020,000–1,020,009; held-out 2:1 1,030,000–1,030,009.
- Pilot and formal are disjoint.

## Gates

| Gate | Threshold |
|---|---|
| H1 base skill | count MPNN base R² ≥0.20 |
| H2 generic held-out | relative MAE ≤0.20 |
| H3 model ordering | count MPNN relative MAE ≤0.5 × mean MPNN relative MAE |
| H4 no queue formula | generic features exclude the queue prediction |
| H5 no leakage | disjoint layout seeds |
| H6 metrics complete | all models report base/held-out metrics |

## Freeze rule

- If H1–H6 pass, report a **generic relational method result** and recommend a
  new benchmark version with the count/sum model as a headline baseline. Do not
  change `factory-v0.9`.
- If H2/H3 fail, report a negative; the queue prior remains the active
  ingredient for the merge task.
- No post-hoc tuning of the merge ratios, seeds, feature set, or gates after the
  formal block.

## Analysis

- Report base R², held-out R², MAE, relative MAE, and the queue-linear
  reference.
- Report whether the sum/global model learns the 3:1 → 2:1 trend.
- Explain the low-variance R² pathology; relative MAE is the headline.
- Negative results go first.
