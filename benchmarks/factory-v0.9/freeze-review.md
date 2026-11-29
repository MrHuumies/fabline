# `factory-v0.9` freeze review

- **Status:** frozen as `factory-v0.9` (spatial-composition tier; queue-aware
  merge-composition standard task)
- **Version:** 0.9.0
- **Package release:** 0.10.0
- **Date:** 2026-11-29
- **Scope:** compositional merge generalization after the `factory-v0.7` merge
  challenge
- **Related:** [card](card.md), [spec](spec.md), experiment 0103, RFC 0033,
  ADR 0044/0045
- **Predecessor:** `factory-v0.7` and `factory-v0.8` remain immutable

## Decision summary

`factory-v0.9` freezes one **queue-aware merge-composition** task:

- Train on straight layouts plus the shared-assembler merge; test on the
  held-out shared-furnace merge.
- A one-dimensional linear calibration of the steady-state queueing feature
  reaches held-out relative MAE **0.095** (MAE 2.619; label mean 27.62).
- The raw queue reference is 0.131; the CNN is 0.367 and the entity MPNN is
  1.030.
- All five registered gates pass.
- The task is **standard** for the queue-aware baseline. The generic CNN/MPNN
  are retained as challenge diagnostics because they miss the held-out
  bottleneck.

This is a **method consolidation**, not a change to frozen `factory-v0.7`. The
007 merge-topology task remains a challenge with its own R² gate; 0.9 uses a
different train/test split and relative-MAE metric.

## Evidence

Formal runner, 2026-11-29:

```bash
.venv/bin/python -m fabline benchmark-v09 --out results/factory-v0.9
.venv/bin/python -m fabline benchmark-v09 --out results/factory-v0.9 \
  --check-expected benchmarks/factory-v0.9/expected/summary.json
```

The contract check reports **0 mismatches**.

| Model | Base R² | Held-out R² | Held-out MAE | Relative MAE |
|---|---:|---:|---:|---:|
| Queue-linear | 0.723 | −1.100 | 2.619 | **0.095** |
| Raw queue reference | — | −2.114 | 3.631 | 0.131 |
| CNN | — | −16.526 | 10.142 | 0.367 |
| Entity MPNN | — | −130.575 | 28.438 | 1.030 |

Held-out label mean/std: 27.62 / 2.50.

Gates:

| Gate | Result |
|---|---|
| H1 base skill | pass |
| H2 queue-linear relative MAE | pass, 0.095 |
| H3 model ordering | pass |
| H4 no seed leakage | pass |
| H5 metrics complete | pass |

## Why standard

The queue-linear calibration is a learned model on an explicit bottleneck
feature. It clears the relative-MAE and ordering gates on a fresh layout-seed
block. The task is therefore standard **for the queue-aware baseline**. The
generic grid/graph models are not the registered best baseline; they are
diagnostics that show the queue prior is the active ingredient.

Do not present this as a generic spatial-learning win. The queue feature is
hand-crafted; a generic model that learns the bottleneck from base layouts is
still open.

## Freeze gates

- [x] Default world hash and v0.1–v0.8 assets unchanged.
- [x] H1–H5 pass on the formal block.
- [x] Queue-linear and queue-reference metrics are deterministic and checked.
- [x] Generic CNN/MPNN scores are recorded but not compared exactly.
- [x] Expected summary checked in; no timing fields.
- [x] Expected-summary check: **0 mismatches**.
- [x] Runner and check command documented.
- [x] Task card, spec, ADR, and RFC agree.
- [x] Public/private export matches.
- [x] Tag-triggered `factory-v0.9` check exists and passes.

## Risks

- The queue feature is a hand-crafted prior, not a generic learned
  representation.
- The held-out merge is a fixed template; random merge grammars are out of
  scope.
- R² is negative on the held-out shift because the target variance is small;
  relative MAE is the registered metric.
- The generic CNN/MPNN failure is a diagnostic, not the headline.
- The benchmark version and package release differ (0.9.0 vs 0.10.0), as with
  the delayed spatial tier.
