# Task card — world junction backpressure prediction

- **Task ID:** `factory.junction.backpressure.v1`
- **Version:** 0.1.0
- **Status:** diagnostic; positive (0130); no benchmark freeze
- **World:** `FactoryWorld` + `JunctionConfig(enabled=True)`
- **Owner:** FABLINE
- **Date:** 2026-12-01

## Phenomenon

Given only the initial layout graph of a junction-enabled factory, predict how
much backpressure the line will experience over 500 ticks. Blocked ticks depend
on path length, split/merge placement, and downstream bottlenecks, not only on
entity counts or the gear family.

## Contract

- **Observation:** initial `junctions.v1` graph (24 node features, adjacency,
  mask). All buffers empty; no rollout state.
- **Label:** total blocked ticks / entity count after 500 ticks.
- **Dataset:** 14 deterministic fixed-downstream variants from 0129.
- **Split:** leave-one-out cross-validation.
- **Metrics:** MAE, R², Spearman rank correlation.
- **Episode:** 500 ticks, deterministic; no stochastic seeds.

## Dataset

| Family | Variants | Gears | Blocked/entity range |
|---|---:|---:|---:|
| linear | 4 | 26 | 69.5–173.7 |
| split+merge | 9 | 36 | 180.3–210.8 |
| merge-miners | 1 | 26 | 173.9 |

Gear labels are binary (26/36); blocked-per-entity labels are 14 distinct
values. The task therefore tests backpressure structure, not gear-family
classification.

## Baselines and results — 0130

LOOCV:

| Model | MAE | R² | Spearman |
|---|---:|---:|---:|
| mean | 31.30 | -0.160 | — |
| ridge_counts | 27.22 | -0.052 | 0.385 |
| gbdt_counts | 23.66 | 0.323 | 0.398 |
| ridge_positions | 24.81 | 0.395 | 0.275 |
| **graph** | **18.94** | **0.380** | **0.864** |

The graph model has the best MAE and rank correlation. Counts capture some
signal but cannot explain within-family variation.

## Gates

| Gate | Threshold | 0130 |
|---|---|---|
| H1 dataset valid | 14 variants, fixed downstream, positive labels, deterministic | pass |
| H2 label diversity | ≥10 distinct blocked-per-entity labels | pass, 14 |
| H3 count baseline | best count MAE ≤0.90 × mean | pass, 23.66 ≤28.17 |
| H4 graph gain | graph MAE ≤0.80 × mean | pass, 18.94 ≤25.04 |
| H5 graph beats tabular | graph MAE ≤ every tabular baseline | pass |
| H6 graph rank | Spearman ≥0.70 | pass, 0.864 |
| H7 reported | settings/predictions reported | pass |

## Known pitfalls

- Only 14 deterministic variants; the graph model is small but the dataset is
  not a general benchmark.
- The input is the initial layout, not a rollout or dynamic buffer state.
- Gear labels are binary; do not reuse this as a gear ranker.
- Positions improve R² but not rank; MAE and Spearman tell different stories.
- No frozen split, seed, or expected summary.
- Do not tune graph width/layers/epochs after 0130.

## Version

`factory.junction.backpressure.v1` / 0.1.0. Not a frozen benchmark.
