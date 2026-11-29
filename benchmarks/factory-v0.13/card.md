# Benchmark card — factory-v0.13

- **Status:** frozen; causal-root-cause tier; **standard**
- **Version:** 0.13.0
- **Package release:** 0.14.0
- **Date:** 2026-11-29
- **World:** task-layer fault-propagation graph; default factory world unchanged
- **Plan:** `root-cause-graph-v0.13`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-v13 --out results/factory-v0.13`
- **Check:** `python -m fabline benchmark-v13 --out results/factory-v0.13 --check-expected benchmarks/factory-v0.13/expected/summary.json`
- **Predecessor:** `factory-v0.12` and earlier benchmarks remain immutable

## What is frozen

One **root-cause diagnosis** task:

| Task | Kind | Status | Observation | Label |
|---|---|---|---|---|
| root-cause | causal / classification | **standard** | graph + 6 candidate nodes + 4 leaf sensors | one-hot root candidate |

A hidden root fails on a seeded DAG; severity propagates forward; four leaf
sensors report noisy severity. The model must rank the candidate roots. Train
and test use different topology families, so a model that memorizes a fixed
graph does not transfer.

## Formal result

Train families 0/1 (160 episodes each, seeds 95000/96000); validation family 2
(80, 97000); test family 3 (160, 99000). 3,360 candidate rows; positive rate
1/6.

| Model | Val top-1 | Test top-1 | Test top-3 | Test MRR | Test ECE |
|---|---:|---:|---:|---:|---:|
| prior | — | 0.156 | 0.500 | 0.402 | — |
| downstream | — | 0.319 | 0.775 | 0.571 | — |
| flat_gbdt | 0.237 | 0.294 | 0.719 | 0.547 | 0.079 |
| flat_mlp | 0.225 | 0.275 | 0.700 | 0.521 | 0.033 |
| graph_gbdt | 0.662 | 0.619 | 0.956 | 0.778 | 0.094 |
| graph_mlp | **0.725** | **0.6625** | **0.981** | **0.817** | **0.025** |

Selected: graph MLP, flat GBDT.

Gates:

| Gate | Result |
|---|---|
| H1 task validity | **pass**, +0.163 over prior |
| H2 graph gain | **pass**, +0.369 over flat |
| H3 root-cause | **pass**, 0.6625 |
| H4 calibration | **pass**, 0.025 |
| H5 replay | pass |
| H6 frozen hash | pass |

## Why standard

All six gates pass. The graph-feature MLP reaches **0.6625 top-1** and **0.981
top-3** on the held-out random DAG, versus 0.294 for the best flat model, 0.156
for the train prior, and 0.319 for the scripted downstream heuristic. The graph
gain is large and the probabilities are calibrated (ECE 0.025).

The pilot was optimistic: graph MLP **0.781** on different seeds. The formal
block is **0.6625**; report the formal number. H3 is not lowered.

## Baselines

- Prior: most frequent root candidate in train.
- Downstream: distance-weighted sensor severity (scripted).
- Flat GBDT/MLP: candidate descriptors + sensor vector; no graph features.
- Graph GBDT/MLP: flat + reachability, distance, active sensors,
  distance-weighted severity, upstream flags.
- Model selection uses validation top-1; gates use the selected model on test.

## Caveats

- This is **root-cause diagnosis**, not full edge recovery. The graph and causal
  direction are observed.
- Graph features are hand-crafted, not an end-to-end GNN.
- One held-out topology family; topology diversity is limited.
- The topology families, noise, and transmittance are design choices, not tuned
  per model.
- The task layer is not canonical world state.
- The default world hash gate is a non-interference check, not evidence about
  factory faults.

## Changelog

- 2026-11-29 — root-cause graph standard freeze.
