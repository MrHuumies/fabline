# Benchmark card — factory-v0.7

- **Status:** frozen; spatial tier
- **Version:** 0.7.0
- **Package release:** 0.9.0
- **Date:** 2026-11-29
- **World:** `factory-0.1.0` + opt-in spatial topologies
- **Plan:** `spatial-v0.7`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline spatial-v07 --out results/factory-v0.7`
- **Check:** `python -m fabline spatial-v07 --out results/factory-v0.7 --check-expected benchmarks/factory-v0.7/expected/summary.json`
- **Check scope:** the expected summary pins gates, seed/dataset counts, and the
  deterministic queueing reference. CNN/MPNN scores are hardware-sensitive and
  are recorded in the report, not compared exactly.
- **Predecessor:** `factory-v0.8` remains immutable

## What is frozen

Two independent spatial tasks on the same straight-line base layouts. They are
reported separately; there is no combined spatial leaderboard score.

| Task | Kind | Status | Train | Test |
|---|---|---|---|---|
| path-shift | regression | **standard** | straight lines | bent and wall-gap layouts |
| merge-topology | regression | **challenge** | straight lines | shared-furnace and shared-assembler merges |

The benchmark version is 0.7.0 because the 0.8.0 scope names the spatial tier
`factory-v0.7`. It was frozen after the fault tier (`factory-v0.8`); the package
release is 0.9.0. The two benchmark versions are independent and immutable.

The default world hash and frozen v0.1–v0.8 assets are unchanged.

## Formal result — path shift (standard)

Train on 16×8, 20×12, and 24×16 straight-line layouts; test on 24×20 bent and
wall-gap layouts. Target: future score over 100 ticks, normalized per miner.

| Model | Base R² | Bend R² | Wall R² | Read |
|---|---:|---:|---:|---|
| CNN | 0.973 | 0.830 | 0.835 | loses 0.140 mean R² on path shift |
| Entity MPNN | 1.000 | 0.987 | 0.989 | retains 0.988 mean R² |
| Best tabular | — | — | 0.423 mean | does not close the gap |

Gates:

| Gate | Result |
|---|---|
| H1 base skill | pass, CNN 0.973 |
| H2 CNN path gap | **pass**, 0.140 |
| H3 MPNN retention | **pass**, 0.988 |
| H4 model ordering | **pass**, MPNN 0.988 vs CNN 0.832 |
| H5 no seed leakage | pass |
| H6 metrics complete | pass |

The task is a standard spatial generalization result: the entity graph model
retains performance when the production path bends or passes through a wall
gap, while the CNN loses a material amount.

## Formal result — merge topology (challenge)

Train on straight lines; test on two unseen merge topologies. The target is
per-miner throughput, so the merge penalty is visible.

| Model | Base R² | Merge furnace R² | Merge assembler R² |
|---|---:|---:|---:|
| CNN | 0.973 | −120.6 | −100.4 |
| Entity MPNN | 1.000 | −116.1 | −56.8 |
| Best tabular | — | — | −89.1 mean |

The negative R² values reflect a low-variance shift target and a large mean
bias: the models predict the straight-line per-miner throughput instead of the
merge bottleneck. The best learned mean shift R² is **−86.5**.

Reference:

- steady-state queueing throughput (scripted): maximum relative MAE **0.131**
  across the two merge shifts;
- true-simulator label generation is the exact upper bound.

Gates:

| Gate | Result |
|---|---|
| H1 base skill | pass, MPNN 1.000 |
| H2 topology gap | pass, mean MPNN gap 87.5 |
| H3 no seed leakage | pass |
| H4 queue reference | pass, max relative MAE 0.131 |
| H5 metrics complete | pass |

Frozen as a **challenge** because the best learned model is far below 0.50 on
the shift. The task is valid: the queueing reference shows the merge bottleneck
is solvable, but the current CNN/MPNN/tabular models do not infer it.

## Why two tasks

The 0099 failure was structural: the large/random shifts kept the same straight
production graph, so the CNN generalized. This benchmark replaces them with:

- a **path** shift where the production graph is unchanged but the geometry is
  new; the entity MPNN generalizes, the CNN does not;
- a **merge** shift where the production graph changes; all current learned
  models fail, and the queueing reference shows the headroom.

The spatial tier now has both a standard result and a challenge boundary.

## Baselines

- CNN on the padded 24×32 grid, 50 epochs, hidden 32.
- Entity MPNN on the padded entity graph, 50 epochs, hidden 32.
- Linear, GBDT, and MLP on the layout-summary vector.
- Steady-state queueing throughput reference (scripted).
- True-simulator label generation (exact upper bound; not a learned baseline).

## Caveats

- The path shift is a geometry shift, not a topology shift; the production graph
  is the same.
- The merge shift is a low-variance target; R² is severe, so MAE and relative
  MAE are reported alongside.
- The queueing reference ignores transients; it is a headroom check, not a
  headline model.
- The MPNN is mean-aggregation; a sum/count-aware relational model is the next
  method question.
- The benchmark version (`factory-v0.7`) predates the package release (`0.9.0`)
  because the fault tier shipped first.
- The spatial tier does not mix layout and belief state.

## Changelog

- 2026-11-29 — spatial freeze: path-shift standard, merge-topology challenge.
