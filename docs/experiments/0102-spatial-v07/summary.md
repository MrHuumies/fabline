# Experiment 0102 — Spatial path-shift and merge-topology

- **Status:** complete (path-shift standard; merge-topology challenge)
- **Date:** 2026-11-29
- **Type:** spatial grammar, `factory-v0.7` freeze
- **Tasks:** `factory.throughput.path-shift.v1` (standard),
  `factory.throughput.merge-topology.v1` (challenge)
- **Code:** `src/fabline/worlds/factory/generator.py`,
  `src/fabline/harness/layout_shift.py`,
  `src/fabline/harness/spatial_v07.py`
- **CLI:** `python -m fabline spatial-v07`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** [`factory-v0.7`](../../../benchmarks/factory-v0.7/card.md)
- **Related:** RFC 0033, ADR 0044, experiments 0097–0099

## Result in one paragraph

**The merge topology is a boundary for the current learned models; the path
shift is a standard relational-generalization win.** On the formal 600k block,
the entity MPNN retains R² **0.988** on bent and wall-gap layouts while the CNN
drops from 0.973 to 0.832 (mean gap **0.140**); the best tabular model reaches
0.423. On the unseen shared-furnace/shared-assembler merges, all learned models
miss the bottleneck: the best learned mean shift R² is **−86.5** (CNN −110.5,
MPNN −86.5, tabular −89.1). The steady-state queueing reference reaches maximum
relative MAE **0.131**, so the task is solvable, but not by the current models.
`factory-v0.7` freezes the path task as **standard** and the merge task as a
**challenge**; the learned gate is not lowered.

## Setup

- Base train layouts: 16×8, 20×12, 24×16 twin; straight lines.
- Path shifts: 24×20 bend and wall-gap; same production graph, new geometry.
- Merge shifts: 24×20 shared furnace (two miners → one furnace) and shared
  assembler (two branches → one assembler); new bottleneck graph.
- Target: future score over 100 ticks, normalized per miner.
- Models: CNN (padded grid), entity MPNN, linear/GBDT/MLP (layout summary), and a
  scripted steady-state queueing reference.
- Formal seeds: base 600,000–600,027; path 630,000/640,000; merge
  610,000/620,000; 16 train / 6 val / 6 test per base, 10 per shift.
- Pilot seeds (500k/510k–540k) are disjoint from the formal block.

## Path-shift results (standard)

| Model | Base R² | Bend R² | Wall R² | Mean shift R² |
|---|---:|---:|---:|---:|
| CNN | 0.973 | 0.830 | 0.835 | 0.832 |
| Entity MPNN | 1.000 | 0.987 | 0.989 | **0.988** |
| Best tabular | — | — | — | 0.423 |

Gates:

| Gate | Result |
|---|---|
| H1 base skill | pass, 0.973 |
| H2 CNN path gap | **pass**, 0.140 |
| H3 MPNN retention | **pass**, 0.988 |
| H4 model ordering | **pass**, 0.988 vs 0.832 |
| H5 no leakage | pass |
| H6 metrics complete | pass |

## Merge-topology results (challenge)

| Model | Base R² | Shared furnace R² | Shared assembler R² |
|---|---:|---:|---:|
| CNN | 0.973 | −120.6 | −100.4 |
| Entity MPNN | 1.000 | −116.1 | −56.8 |
| Best tabular | — | — | −89.1 mean |
| Queue reference | — | relative MAE 0.131 | relative MAE 0.080 |

Gates:

| Gate | Result |
|---|---|
| H1 base skill | pass, 1.000 |
| H2 topology gap | pass, mean MPNN gap 87.5 |
| H3 no leakage | pass |
| H4 queue reference | pass, max relative MAE 0.131 |
| H5 metrics complete | pass |
| Best learned shift R² | **−86.5** → challenge |

## Interpretation

- **The 0099 failure is fixed, not tuned.** The large/random shifts were
  in-distribution-like for the CNN because they kept the same straight-line
  graph. The new path shift changes geometry; the CNN loses 0.140 while the
  entity MPNN retains 0.988. This is the intended relational/spatial separation.
- **The wall is a geometry variation, not a functional obstacle.** The bent and
  wall-gap layouts have the same steady-state per-miner throughput; the CNN gap
  comes from the unseen path/rock pattern, not a new bottleneck.
- **The merge topology is a real boundary.** The target is per-miner throughput;
  the shared-furnace merge roughly halves it. The models predict the
  straight-line mean instead of the bottleneck. The negative R² is amplified by
  the low-variance shift target; MAE and relative MAE show the same failure.
- **The queueing reference is not a learned result.** It is a scripted
  steady-state calculation. It shows the merge is solvable, but a sum/count-aware
  relational model or a queueing-aware baseline is still missing.
- **The two tasks are independent.** The path task is a standard spatial result;
  the merge task is a challenge. They are not summed into one score.

## Freeze decision

`factory-v0.7` is frozen with:

- `path-shift` standard: H1–H6 pass;
- `merge-topology` challenge: H1–H5 pass, best learned shift R² −86.5;
- expected-summary check: **0 mismatches**.
- check scope: gates, seed/dataset counts, and the deterministic queue
  reference; CNN/MPNN scores are hardware-sensitive and are recorded in the
  report rather than compared exactly.

The package release is 0.9.0; the benchmark version is 0.7.0 because the 0.8.0
scope names the spatial tier `factory-v0.7`. The fault tier (`factory-v0.8`)
remains immutable.

## Next

1. A sum/count-aware relational or queueing-aware baseline for the merge task;
   this is a new pre-registration, not a tune of 0102.
2. Do not tune the merge shift, seeds, normalizer, or learned gate.
3. The path-shift standard task is complete; a route-control task is a new
   spatial mechanic.
4. The spatial and fault tiers remain independent.

## Artifacts

- Task cards: [`../../tasks/path-shift.md`](../../tasks/path-shift.md),
  [`../../tasks/merge-topology.md`](../../tasks/merge-topology.md)
- Pre-registration: [`preregistration.md`](preregistration.md)
- Benchmark: [`../../../benchmarks/factory-v0.7/card.md`](../../../benchmarks/factory-v0.7/card.md)
- Raw results: `results/factory-v0.7/` (ignored)
