# Task card — generic merge-family bottleneck

- **Task ID:** `factory.throughput.merge-family.v1`
- **Version:** 0.1.0
- **Status:** frozen in `factory-v0.10`; **standard generic relational task**
- **World:** `factory-0.1.0` + opt-in spatial topologies
- **Owner:** FABLINE
- **Date:** 2026-11-29
- **RFC:** [`0033-0.8.0-spatial-grammar.md`](../rfcs/0033-0.8.0-spatial-grammar.md)
- **ADR:** [`0046-factory-v010-merge-family.md`](../decisions/0046-factory-v010-merge-family.md)
- **Experiment:** [`0104`](../experiments/0104-generic-bottleneck/summary.md)
- **Benchmark:** [`factory-v0.10`](../../benchmarks/factory-v0.10/card.md)

## Phenomenon

Train on a family of production graphs — straight lines, a shared-assembler
merge, and a 3:1 shared-furnace merge — and predict future per-miner throughput
on a held-out 2:1 shared-furnace merge. The task tests whether a generic
relational model learns the merge bottleneck trend without a hand-crafted
queueing formula.

## Contract

- **Train layouts:** 16×8, 20×12, 24×16 twin straight; 24×20 shared-assembler
  merge; 24×20 3:1 shared-furnace merge.
- **Held out:** 24×20 2:1 shared-furnace merge.
- **Target:** future score over 100 ticks, normalized per miner.
- **Episode:** 500 ticks, 200-tick warmup, 10-tick samples.
- **Features:** entity graph, raw counts/ratios, buffers, edges. The analytic
  queueing prediction is not an input to the generic models.
- **Split:** base 1,000,000–1,000,027; shared assembler 1,010,000–1,010,009;
  3:1 merge 1,020,000–1,020,009; held-out 1,030,000–1,030,009.
- **Determinism:** seeded generator; fixed topologies; no default hash change.

## Baselines

| Baseline | Rule |
|---|---|
| Count/sum MPNN | sum aggregation + raw global counts/ratios |
| Mean MPNN | mean aggregation (diagnostic) |
| Linear / GBDT / MLP | layout summary + raw counts/ratios |
| Queue-linear | queueing feature + linear calibration (reference) |
| Queue reference | steady-state formula (scripted reference) |

## Gates

| Gate | Threshold | Result (0104) |
|---|---|---|
| H1 base skill | count MPNN R² ≥0.20 | pass, 0.997 |
| H2 generic held-out | relative MAE ≤0.20 | **pass**, 0.051 |
| H3 model ordering | count MPNN ≤0.5 × mean MPNN | **pass**, 0.051 vs 0.165 |
| H4 no queue formula | no queue prediction in generic features | pass |
| H5 no leakage | disjoint seeds | pass |
| H6 metrics | all models complete | pass |

## Result (0104)

| Model | Base R² | Held-out R² | Held-out MAE | Relative MAE |
|---|---:|---:|---:|---:|
| Count/sum MPNN | 0.997 | **0.489** | **1.419** | **0.051** |
| Queue-linear | — | −0.046 | 2.469 | 0.089 |
| Raw queue reference | — | −2.114 | 3.631 | 0.131 |
| Mean MPNN | 0.999 | −12.645 | 9.153 | 0.331 |

The held-out label mean/std is 27.62 / 2.50.

## Caveats

- This is compositional **interpolation**: the held-out 2:1 merge lies between
  the 1:1 base and the 3:1 training merge.
- Zero-shot merge remains the `factory-v0.7` challenge.
- The merge topologies are fixed templates; no random merge grammar yet.
- The expected check is contract-based; Torch scores are recorded but not
  compared exactly.
- The count model is a generic relational baseline, not a full architecture
  search.

## Changelog

- 2026-11-29 — task card created; frozen in `factory-v0.10`.
