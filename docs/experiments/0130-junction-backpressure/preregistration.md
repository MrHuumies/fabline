# Experiment 0130 — World junction backpressure prediction

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** world task / graph regression
- **Task:** `factory.junction.backpressure.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/junction_backpressure.py`
- **CLI:** `python -m fabline junction-backpressure`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0042, ADR 0056, experiments 0127–0129

## Question

Can the initial `junctions.v1` layout graph predict **blocked ticks per entity**
over a 500-tick run, and does a graph model beat simple count and positional
baselines? The 0129 audit showed the gear label is binary but blocked ticks have
14 distinct levels, so this is the non-trivial world-level label.

## Dataset

- 14 deterministic upstream variants from the 0129 audit:
  - 4 linear (furnace x = 3–6);
  - 9 split+merge (east/south furnace x = 4–6);
  - 1 merge-miners control.
- Fixed downstream from 0128 (one assembler, one depot, single input corridor).
- Label: total blocked ticks / entity count after 500 ticks.
- Initial observation: `junctions.v1` graph; all buffers empty.
- No dynamic state in the input; the model sees only layout structure.

## Baselines

- **mean** — training-label mean.
- **ridge_counts** — ridge regression on entity counts by type and total.
- **gbdt_counts** — histogram gradient boosting on the same counts.
- **ridge_positions** — ridge regression on per-type counts and mean x/y
  positions (15 features).
- **graph** — 2-layer message-passing encoder over `junctions.v1` node features
  (24), adjacency, and the count vector; global mean pool + regression head.

## Protocol

- Leave-one-out cross-validation over all 14 variants.
- Metrics: MAE, R², Spearman rank correlation.
- Graph settings fixed before the formal run: hidden 32, 2 layers, 120 epochs,
  Adam 1e-2, weight decay 1e-4, full-batch training, seed 0.
- Baselines: ridge alpha 1.0; GBDT 100 iterations, depth 2, min leaf 2, seed 0.

## Pilot (design check)

LOOCV on the 14 variants:

| Model | MAE | R² | Spearman |
|---|---:|---:|---:|
| mean | 31.3 | -0.16 | — |
| ridge_counts | 27.2 | -0.05 | 0.39 |
| gbdt_counts | 23.7 | 0.32 | 0.40 |
| ridge_positions | 24.8 | 0.40 | 0.27 |
| graph | **18.9** | **0.38** | **0.86** |

The graph model has the best MAE and rank correlation; counts alone cannot
explain within-family variance. The pilot fixes the model settings; the formal
run repeats the same deterministic protocol.

## Gates

| Gate | Threshold |
|---|---|
| H1 dataset valid | 14 variants, fixed downstream, positive labels, deterministic hashes |
| H2 label diversity | ≥10 distinct blocked-per-entity labels |
| H3 count baseline | best count baseline MAE ≤0.90 × mean MAE |
| H4 graph gain | graph MAE ≤0.80 × mean MAE |
| H5 graph beats tabular | graph MAE ≤ every tabular baseline MAE |
| H6 graph rank | Spearman ≥0.70 |
| H7 reported | models, metrics, predictions, and settings reported |

## Freeze rule

- All gates pass: report a positive backpressure prediction baseline. Do not
  freeze a benchmark; the dataset is 14 fixed variants.
- H3 fails: the label is not predictable from structure; report a negative.
- H4/H5 fail: the graph model is not better than tabular baselines; report the
  negative and keep the task diagnostic.
- H6 fails: rank ordering is not learned even if MAE is low.
- H1/H2 fail: dataset/audit issue; fix it first.

## Analysis

- Report per-model MAE/R²/Spearman and per-variant predictions.
- Compare graph vs counts and vs positions.
- State clearly that the input is the initial layout, not a rollout.
- Positive/negative results go first.
- This is a small diagnostic dataset, not a benchmark.

## Do not

- Tune graph width, layers, epochs, or folds after the formal run.
- Add dynamic observations or rollout features to the input.
- Freeze a benchmark on 14 variants.
- Retune 0124–0129.
