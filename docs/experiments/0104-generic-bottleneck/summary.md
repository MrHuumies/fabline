# Experiment 0104 — Generic bottleneck learning on a merge family

- **Status:** complete (positive; frozen in `factory-v0.10`)
- **Date:** 2026-11-29
- **Type:** spatial method experiment; generic relational model, no queue formula
- **Task:** `factory.throughput.merge-family.v1`
- **Code:** `src/fabline/harness/merge_family.py`,
  `src/fabline/harness/models/gnn.py`, `src/fabline/worlds/factory/generator.py`
- **CLI:** `python -m fabline merge-family`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** [`factory-v0.10`](../../../benchmarks/factory-v0.10/card.md)
- **Related:** experiment 0103, `factory-v0.7` zero-shot merge challenge

## Result in one paragraph

**A generic count/sum relational model learns the merge bottleneck without the
queue formula.** Train on straight layouts plus a shared-assembler merge and a
3:1 shared-furnace merge; test on the held-out **2:1** shared-furnace merge. The
count/sum MPNN reaches held-out **R² 0.489**, MAE **1.419**, relative MAE
**0.051**, beating the queue-linear reference (0.089), the raw queue reference
(0.131), and the mean-aggregation MPNN (0.331). All six gates pass. This
resolves the main caveat of `factory-v0.9`: with a merge family in training, the
bottleneck is learnable by a generic relational model. The zero-shot merge
challenge in `factory-v0.7` remains open.

## Setup

- Train:
  - 16×8, 20×12, 24×16 twin straight layouts;
  - 24×20 shared-assembler merge (2 miners → 2 furnaces → 1 assembler);
  - 24×20 3:1 shared-furnace merge (3 miners → 1 furnace → 1 assembler).
- Held out: 24×20 2:1 shared-furnace merge.
- Target: future score over 100 ticks, normalized per miner.
- Features: entity graph, raw counts/ratios, buffers, edges. **No queueing
  formula** for the generic models.
- Formal seeds: base 1,000,000–1,000,027; shared assembler 1,010,000–1,010,009;
  3:1 merge 1,020,000–1,020,009; held-out 1,030,000–1,030,009.
- The pilot 900k block is disjoint.

## Results

| Model | Base R² | Held-out R² | Held-out MAE | Relative MAE |
|---|---:|---:|---:|---:|
| Count/sum MPNN | 0.997 | **0.489** | **1.419** | **0.051** |
| Queue-linear reference | — | −0.046 | 2.469 | 0.089 |
| Raw queue reference | — | −2.114 | 3.631 | 0.131 |
| Mean MPNN (diagnostic) | 0.999 | −12.645 | 9.153 | 0.331 |

Held-out label mean/std: 27.62 / 2.50.

## Gates

| Gate | Result |
|---|---|
| H1 base skill | pass, 0.997 |
| H2 generic held-out relative MAE ≤0.20 | **pass**, 0.051 |
| H3 count MPNN ≤0.5 × mean MPNN | **pass**, 0.051 vs 0.165 |
| H4 no queue formula | pass |
| H5 no seed leakage | pass |
| H6 metrics complete | pass |

## Interpretation

- **The generic model closes the gap.** The count/sum MPNN is slightly better
  than the queue-linear calibration on this split and has a positive held-out
  R². The queue prior is no longer required once the training distribution
  contains a merge family.
- **Aggregation matters.** The mean-aggregation MPNN fails; the sum aggregation
  and raw count/ratio features carry the merge-family trend.
- **This is interpolation, not zero-shot.** The held-out 2:1 merge lies between
  the 1:1 straight base and the 3:1 training merge. Zero-shot remains the
  `factory-v0.7` challenge.
- **The task is standard for the generic baseline.** The mean MPNN is retained
  as a challenge diagnostic.

## Freeze outcome

H1–H6 pass: frozen as `factory-v0.10` with the generic count/sum MPNN as the
headline baseline. `factory-v0.7` and `factory-v0.9` are unchanged.

## Next

1. Zero-shot merge remains the `factory-v0.7` challenge; do not tune 0102/0104.
2. A random merge grammar or graph-transformer/DeepSets comparison is a new
   pre-registration.
3. Route-control is the next spatial mechanic if new coverage is the priority.

## Artifacts

- Task card: [`../../tasks/merge-family.md`](../../tasks/merge-family.md)
- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/factory-v0.10/` (ignored)
