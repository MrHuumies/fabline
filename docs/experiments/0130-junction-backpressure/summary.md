# Experiment 0130 — World junction backpressure prediction

- **Status:** complete (positive diagnostic; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** world task / graph regression
- **Task:** `factory.junction.backpressure.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/junction_backpressure.py`
- **CLI:** `python -m fabline junction-backpressure`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0042, ADR 0056, experiments 0127–0129

## Result in one paragraph

**Initial layout structure predicts world backpressure, and the graph model is
the best ranker.** On 14 deterministic variants under leave-one-out CV, the
graph model reaches **MAE 18.94** and **Spearman 0.864**, versus mean MAE 31.30,
GBDT-on-counts 23.66, and positional-ridge 24.81. Counts capture some signal but
cannot explain within-family variation; positions improve R² but have weak rank
correlation. All seven pre-registered gates pass. The dataset is 14 hand-
specified variants, so this is a positive diagnostic, **not a frozen benchmark**.

## Dataset

- 14 deterministic upstream variants from 0129:
  - 4 linear (furnace x = 3–6);
  - 9 split+merge (east/south furnace x = 4–6);
  - 1 merge-miners control.
- Fixed downstream from 0128: one input belt, one assembler, one depot, single
  feed corridor.
- Label: blocked ticks / entity count after 500 ticks.
- Initial `junctions.v1` graph; all buffers empty.
- Gear labels are binary (26/36); blocked-per-entity labels are 14 distinct
  values (69.5–210.8).

## Formal results

Leave-one-out cross-validation:

| Model | MAE | R² | Spearman |
|---|---:|---:|---:|
| mean | 31.30 | -0.160 | — |
| ridge_counts | 27.22 | -0.052 | 0.385 |
| gbdt_counts | 23.66 | 0.323 | 0.398 |
| ridge_positions | 24.81 | 0.395 | 0.275 |
| **graph** | **18.94** | **0.380** | **0.864** |

Graph predicted vs actual (selected):

| Variant | Actual | Graph |
|---|---:|---:|
| linear_f3 | 69.5 | 139.9 |
| linear_f6 | 173.7 | 104.9 |
| split_e4_s4 | 210.8 | 193.8 |
| split_e6_s6 | 180.3 | 181.6 |
| merge_miners | 173.9 | 120.0 |

The graph model underestimates the extreme linear and merge-miner labels but
orders the family and most variants correctly.

## Gates

| Gate | Result |
|---|---|
| H1 dataset valid | **pass**, 14 variants, fixed downstream, deterministic |
| H2 label diversity | **pass**, 14 distinct labels |
| H3 count baseline | **pass**, 23.66 ≤ 0.90 × 31.30 |
| H4 graph gain | **pass**, 18.94 ≤ 0.80 × 31.30 |
| H5 graph beats tabular | **pass**, 18.94 < 23.66 |
| H6 graph rank | **pass**, 0.864 ≥ 0.70 |
| H7 reported | pass |

## Interpretation

- **Backpressure is structurally predictable.** The graph model learns path
  length and split/merge placement from the initial layout; counts alone leave
  the within-family variation unexplained.
- **MAE and rank tell different stories.** Positional ridge has a slightly
  higher R² than the graph (0.395 vs 0.380) but a much weaker Spearman (0.275 vs
  0.864). The graph model is the better ordering model.
- **The graph underestimates extremes.** It predicts the linear family around
  105–140 and merge-miners at 120, missing the highest/lowest labels. More data
  or a stronger encoder is needed for calibration, not just ranking.
- **The task is diagnostic.** Fourteen hand-specified variants are enough to
  show the signal but not enough for a frozen benchmark or a strong
  generalization claim.

## Next

1. Do not freeze a benchmark on 14 variants.
2. Expand the dataset with more topologies or a free-form control task; keep the
   graph model as the ranker baseline.
3. Pin `JunctionConfig` in replay manifests for junction-enabled datasets.
4. Keep the gear label out of this task; it is binary and family-determined.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Dataset card: [`../../datasets/junction-backpressure-v0.1.md`](../../datasets/junction-backpressure-v0.1.md)
- Raw results: `results/junction-backpressure/` (ignored)
