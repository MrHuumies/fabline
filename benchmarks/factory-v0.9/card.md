# Benchmark card — factory-v0.9

- **Status:** frozen; spatial-composition tier
- **Version:** 0.9.0
- **Package release:** 0.10.0
- **Date:** 2026-11-29
- **World:** `factory-0.1.0` + opt-in spatial topologies
- **Plan:** `merge-composition-v0.9`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-v09 --out results/factory-v0.9`
- **Check:** `python -m fabline benchmark-v09 --out results/factory-v0.9 --check-expected benchmarks/factory-v0.9/expected/summary.json`
- **Predecessor:** `factory-v0.7` and `factory-v0.8` remain immutable

## What is frozen

One **queue-aware compositional merge** task:

| Task | Kind | Status | Train | Held out |
|---|---|---|---|---|
| merge-composition | regression | **standard** | straight lines + shared-assembler merge | shared-furnace merge |

The task tests whether an explicit bottleneck/queue feature can carry to an
unseen merge topology. Generic grid and graph models are **challenge
diagnostics**, not the registered headline baseline.

The benchmark version is 0.9.0; the package release is 0.10.0. It follows the
frozen `factory-v0.7` (path/merge) and `factory-v0.8` (fault tier).

## Formal result

Train on 16×8, 20×12, 24×16 twin straight layouts plus the 24×20
shared-assembler merge; test on the held-out 24×20 shared-furnace merge.
Target: future score over 100 ticks, normalized per miner.

| Model | Base R² | Held-out R² | Held-out MAE | Relative MAE |
|---|---:|---:|---:|---:|
| Queue-linear calibration | 0.723 | −1.100 | 2.619 | **0.095** |
| Raw queue reference | — | −2.114 | 3.631 | 0.131 |
| CNN (diagnostic) | — | −16.526 | 10.142 | 0.367 |
| Entity MPNN (diagnostic) | — | −130.575 | 28.438 | 1.030 |

Held-out label mean/std: **27.62 / 2.50**.

Gates:

| Gate | Result |
|---|---|
| H1 base skill | pass, 0.723 |
| H2 queue-linear relative MAE ≤0.20 | **pass**, 0.095 |
| H3 queue-linear ≤0.5 × best MPNN/CNN | **pass**, 0.095 vs 0.184 |
| H4 no seed leakage | pass |
| H5 metrics complete | pass |

## Why standard

The registered best baseline — a one-dimensional linear calibration of the
queueing feature — clears the relative-MAE gate and the model-ordering gate. The
task is standard for the **queue-aware** baseline. The generic CNN/MPNN are
retained as challenge diagnostics because they predict the straight-line mean
and miss the held-out bottleneck.

R² is negative on the held-out shift because the target variance is small; a
2.6-point bias dominates it. Relative MAE is the headline metric; this is stated
in the task card and spec.

## Baselines

- Queue-linear: linear calibration on the steady-state queueing feature.
- Raw queue reference: scripted queueing throughput.
- Full-feature linear/GBDT/MLP.
- Entity MPNN and padded-grid CNN (challenge diagnostics).

## Caveats

- The queue feature is a hand-crafted bottleneck prior; this is not a generic
  spatial-learning win.
- The held-out merge is a fixed template; no random merge grammar yet.
- The generic models are diagnostics; do not headline their failure as the
  benchmark's primary result.
- The expected-summary check pins the deterministic queue/sklearn metrics and
  gates; CNN/MPNN scores are Torch CPU-sensitive and are recorded but not
  compared exactly.
- `factory-v0.7` remains the merge-topology challenge with its R² gate; this is
  a different train/test split and metric.

## Changelog

- 2026-11-29 — merge-composition freeze: queue-aware standard task, generic
  grid/graph challenge diagnostics.
