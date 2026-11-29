# Experiment 0103 — Queue-aware merge composition

- **Status:** complete (positive method result; not a benchmark freeze)
- **Date:** 2026-11-29
- **Type:** spatial method experiment
- **Task candidate:** `factory.throughput.merge-composition.v1`
- **Code:** `src/fabline/harness/merge_composition.py`
- **CLI:** `python -m fabline merge-composition`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** `factory-v0.7` unchanged; `factory-v0.8` unchanged

## Result in one paragraph

**A queue-aware learned calibration generalizes to a held-out merge topology
where the grid and graph models do not.** Train on straight layouts plus the
shared-assembler merge; test on the held-out shared-furnace merge. The
one-dimensional linear calibration of the queueing feature reaches held-out
**relative MAE 0.095** (MAE 2.62; label mean 27.62), beating the raw queue
reference (0.131), the CNN (0.367), and the entity MPNN (1.03). The held-out R²
is negative (−1.10) because the merge target has small variance (std 2.50); a
2.6-point bias dominates R². MAE/relative MAE is the meaningful metric here.
All five registered gates pass. This is a positive method result and a candidate
for a new benchmark version; it does not change frozen `factory-v0.7`.

## Setup

- Train: 16×8, 20×12, 24×16 twin straight layouts plus the 24×20
  shared-assembler merge.
- Held-out test: 24×20 shared-furnace merge (two miners → one furnace → one
  assembler).
- Target: future score over 100 ticks, normalized per miner.
- Features: layout-summary vector, entity counts/ratios, and a steady-state
  queueing prediction.
- Models:
  - queue-linear: one-dimensional linear calibration on the queue feature;
  - raw queue reference (scripted);
  - full-feature linear/GBDT/MLP;
  - entity MPNN;
  - padded-grid CNN.
- Formal seeds: base 800,000–800,027; held-out 820,000–820,009. The design peek
  used 700k/720k and is disjoint.
- The held-out label mean/std is 27.62 / 2.50.

## Results

| Model | Base R² | Held-out R² | Held-out MAE | Relative MAE |
|---|---:|---:|---:|---:|
| queue-linear | 0.723 | −1.100 | 2.619 | **0.095** |
| raw queue reference | — | −2.114 | 3.631 | 0.131 |
| CNN | — | −16.526 | 10.142 | 0.367 |
| entity MPNN | — | −130.575 | 28.438 | 1.030 |

## Gates

| Gate | Result |
|---|---|
| H1 base skill | pass |
| H2 held-out queue-linear relative MAE ≤0.20 | **pass**, 0.095 |
| H3 queue-linear ≤0.5 × best MPNN/CNN | **pass**, 0.095 vs 0.184 |
| H4 no seed leakage | pass |
| H5 metrics complete | pass |

## Interpretation

- **The bottleneck feature is the active ingredient.** The generic grid/graph
  models still predict the straight-line mean; the queue feature carries the
  held-out merge's lower throughput and the linear calibration transfers.
- **R² is misleading on this shift.** The held-out target std is 2.50; a small
  mean bias yields a large negative R² even when MAE is near the label noise.
  The task should use relative MAE for the merge-composition gate.
- **The raw queue reference is strong but the calibrated model is better.** The
  calibration corrects the analytical reference's 3.6-point bias to 2.6 points.
- **This is a method result, not a frozen benchmark.** `factory-v0.7` remains a
  challenge with its R² gate. A new benchmark version with a relative-MAE gate
  and the queue-aware baseline is the next decision.

## Freeze rule outcome

H1–H5 pass: report the positive method result and recommend a new spatial
benchmark version for merge composition. Do not modify `factory-v0.7`; do not
tune 0103 after this block.

## Next

1. Decide whether to freeze a `factory-v0.9` merge-composition task with a
   relative-MAE gate and the queue-aware baseline.
2. Keep the generic grid/graph merge result as the challenge reference.
3. Do not treat the queue-linear result as a generic spatial win; it is a
   queueing-aware prior.

## Artifacts

- Task card: [`../../tasks/merge-composition.md`](../../tasks/merge-composition.md)
- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/merge-composition/` (ignored)
