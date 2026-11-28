# Experiment 0102 — Spatial path-shift and merge-topology

- **Status:** preregistered
- **Date:** 2026-11-29
- **Type:** spatial grammar, `factory-v0.7` candidate
- **Tasks:** `factory.throughput.path-shift.v1` (standard),
  `factory.throughput.merge-topology.v1` (challenge candidate)
- **Code:** `src/fabline/worlds/factory/generator.py`,
  `src/fabline/harness/layout_shift.py`,
  `src/fabline/harness/spatial_v07.py`
- **CLI:** `python -m fabline spatial-v07`
- **Benchmark:** `factory-v0.7` candidate; `factory-v0.8` unchanged
- **Related:** RFC 0033, ADR 0044, experiments 0097–0099

## Question

Can spatial/relational models generalize to **unseen path geometry** and
**unseen production topology**, rather than only to larger maps with the same
straight-line graph?

The 0099 failure was structural: the large/random shifts kept the same
straight-line production graph, so the CNN generalized. This block replaces
those shifts with:

- a **bent / wall-gap path** shift (same production graph, new geometry);
- a **merge topology** shift (new bottleneck graph: two miners feed one furnace,
  or two furnaces feed one shared assembler).

## Hypotheses

### Path shift (standard)

- H1 base skill: CNN base R² ≥0.20.
- H2 CNN path gap: mean CNN R² gap over bend and wall ≥0.10.
- H3 MPNN retention: mean entity-MPNN shift R² ≥0.90.
- H4 model ordering: MPNN mean shift R² ≥ CNN mean shift R² +0.10.
- H5 no seed leakage: base train/val/test and shift seeds are disjoint.
- H6 metrics complete: every model reports base and shift metrics.

### Merge topology (challenge candidate)

- H1 base skill: MPNN base R² ≥0.20.
- H2 topology gap: mean MPNN R² gap over the two merge shifts ≥0.10.
- H3 no seed leakage.
- H4 queue reference: the steady-state queueing reference has relative MAE
  ≤0.20 on both merge shifts.
- H5 metrics complete.
- **Challenge rule:** if H1–H5 pass but the best learned mean shift R² is
  <0.50, freeze as a **challenge**; do not lower the learned gate.

## Environment

- Base layouts: 16×8 gear (one straight line), 20×12 gear (one straight line),
  24×16 random twin (two straight lines).
- Path shifts: 24×20 bend line (miner → north → corner → east → furnace →
  assembler → depot), 24×20 wall-gap variant (a vertical rock wall with a gap
  at the path row).
- Merge shifts:
  - 24×20 shared furnace: two miners feed one furnace from north/south; one
    assembler and one depot.
  - 24×20 shared assembler: two miner→furnace branches feed one assembler from
    west/south; one depot.
- Target: future score over 100 ticks, normalized per miner.
- Episode: 500 ticks, 200-tick warmup, 10-tick samples.
- Models:
  - CNN on the padded 24×32 grid;
  - entity MPNN on the padded entity graph;
  - linear / GBDT / MLP on the layout-summary vector;
  - steady-state queueing reference (scripted, no learning).
- Seeds:
  - pilot: base 500,000–500,027; path shifts 530,000/540,000; merge shifts
    510,000/520,000; 16 train / 6 val / 6 test per base; 10 per shift.
  - formal: base 600,000–600,027; path shifts 630,000/640,000; merge shifts
    610,000/620,000; same counts.
  The pilot and formal blocks are disjoint.

## Conditions

| Condition | Train | Test | Purpose |
|---|---|---|---|
| path-shift | straight base | bend, wall-gap | geometry generalization |
| merge-topology | straight base | shared furnace, shared assembler | bottleneck composition |

The path and merge tasks share the base layouts but are evaluated and reported
separately. They are not combined into one leaderboard score.

## Gates

| Task | Gate | Threshold |
|---|---|---|
| path-shift | H1 base skill | CNN base R² ≥0.20 |
| path-shift | H2 path gap | mean CNN gap ≥0.10 |
| path-shift | H3 MPNN retention | mean MPNN shift R² ≥0.90 |
| path-shift | H4 model ordering | MPNN ≥ CNN +0.10 |
| path-shift | H5 leakage | disjoint seeds |
| path-shift | H6 metrics | all models complete |
| merge-topology | H1 base skill | MPNN base R² ≥0.20 |
| merge-topology | H2 topology gap | mean MPNN gap ≥0.10 |
| merge-topology | H3 leakage | disjoint seeds |
| merge-topology | H4 reference | queue relative MAE ≤0.20 on both shifts |
| merge-topology | H5 metrics | all models complete |

## Freeze rule

- Path H1–H6 pass and merge H1–H5 pass: freeze `factory-v0.7` with a standard
  path-shift task and a challenge/standard merge task according to the learned
  result.
- If path H2/H3/H4 fail, do not freeze the path task; report the null.
- If merge H4 fails, the queue reference is not strong enough to call the merge
  task valid; keep it diagnostic.
- No post-hoc tuning of shift layouts, seeds, normalizer, thresholds, CNN/MPNN
  budgets, or gates after this block.

## Analysis

- Report base and shift R²/MAE for CNN, MPNN, and tabular models.
- Report the CNN path gap, MPNN retention, and model ordering.
- Report the merge learned gaps, best learned shift R², and queue-reference
  relative MAE.
- Report the challenge label honestly; negative results go first.
- Do not compare the 0099 large/random numbers with this block; the shifts are
  different.

## Artifacts

- RFC 0033 / ADR 0044
- Task cards: `docs/tasks/path-shift.md`,
  `docs/tasks/merge-topology.md`
- Raw results: `results/factory-v0.7/` (ignored)
