# Benchmark card — factory-v0.10

- **Status:** frozen; spatial-composition tier
- **Version:** 0.10.0
- **Package release:** 0.11.0
- **Date:** 2026-11-29
- **World:** `factory-0.1.0` + opt-in spatial topologies
- **Plan:** `merge-family-v0.10`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-v10 --out results/factory-v0.10`
- **Check:** `python -m fabline benchmark-v10 --out results/factory-v0.10 --check-expected benchmarks/factory-v0.10/expected/summary.json`
- **Predecessor:** `factory-v0.7`, `factory-v0.8`, and `factory-v0.9` remain immutable

## What is frozen

One **generic merge-family** task:

| Task | Kind | Status | Train | Held out |
|---|---|---|---|---|
| merge-family | regression | **standard** | straight + shared-assembler 2:2:1 + shared-furnace 3:1 | shared-furnace 2:1 |

The task tests whether a generic count/sum relational model learns the
bottleneck trend from a merge family and interpolates to a held-out ratio. The
generic model receives raw entity/graph counts, ratios, buffers, and edges —
**no queueing formula**.

## Formal result

Train on 16×8, 20×12, 24×16 twin straight layouts, the 24×20 shared-assembler
merge, and the 24×20 3:1 shared-furnace merge; test on the held-out 24×20 2:1
shared-furnace merge. Target: future score over 100 ticks, normalized per miner.

| Model | Base R² | Held-out R² | Held-out MAE | Relative MAE |
|---|---:|---:|---:|---:|
| Count/sum MPNN | 0.997 | **0.489** | **1.419** | **0.051** |
| Queue-linear reference | — | −0.046 | 2.469 | 0.089 |
| Raw queue reference | — | −2.114 | 3.631 | 0.131 |
| Mean MPNN (diagnostic) | 0.999 | −12.645 | 9.153 | 0.331 |

The generic count/sum model beats the queue-linear reference and has a positive
held-out R². The mean-aggregation MPNN fails, which is the intended architecture
separation.

Gates:

| Gate | Result |
|---|---|
| H1 base skill | pass, 0.997 |
| H2 generic held-out relative MAE ≤0.20 | **pass**, 0.051 |
| H3 count MPNN ≤0.5 × mean MPNN | **pass**, 0.051 vs 0.165 |
| H4 no queue formula | pass |
| H5 no seed leakage | pass |
| H6 metrics complete | pass |

## Why standard

The generic count/sum MPNN clears the held-out relative-MAE gate and the
model-ordering gate without the queue formula. The task is standard for the
generic relational baseline. The mean MPNN remains a challenge diagnostic.

The held-out 2:1 ratio is between the 1:1 straight base and the 3:1 training
merge, so this is **compositional interpolation**, not zero-shot extrapolation.
That is the point: the model must learn the bottleneck trend from a family.

## Baselines

- Count/sum MPNN: sum aggregation + raw global counts/ratios.
- Mean MPNN: the prior mean-aggregation baseline (diagnostic).
- Full-feature linear/GBDT/MLP on layout summary + raw counts/ratios.
- Queue-linear calibration and raw queue reference (with the queue formula;
  reported as references).

## Caveats

- The held-out ratio is interpolation, not zero-shot extrapolation. Zero-shot
  remains the `factory-v0.7` challenge.
- The merge topologies are fixed templates; random merge grammars are out of
  scope.
- The expected check pins gates, seeds/sample counts, and deterministic
  queue/sklearn metrics; Torch count/mean scores are recorded but not compared
  exactly.
- The count model is a generic relational baseline, but not a full GNN
  architecture search; graph transformer/DeepSets variants are future work.

## Changelog

- 2026-11-29 — merge-family freeze: generic count/sum MPNN standard task.
