# `factory-v0.10` freeze review

- **Status:** frozen as `factory-v0.10` (spatial-composition tier; generic
  merge-family standard task)
- **Version:** 0.10.0
- **Package release:** 0.11.0
- **Date:** 2026-11-29
- **Scope:** generic bottleneck learning after `factory-v0.9`
- **Related:** [card](card.md), [spec](spec.md), experiment 0104, RFC 0033,
  ADR 0044/0045/0046
- **Predecessor:** `factory-v0.7`, `factory-v0.8`, `factory-v0.9` remain immutable

## Decision summary

`factory-v0.10` freezes one **generic merge-family** task:

- Train on straight layouts plus a shared-assembler merge and a 3:1
  shared-furnace merge; test on the held-out 2:1 shared-furnace merge.
- A **count/sum MPNN** with raw counts/ratios and no queue formula reaches
  held-out R² **0.489**, MAE **1.419**, relative MAE **0.051**.
- The queue-linear reference is 0.089; the raw queue reference is 0.131; the
  mean MPNN is 0.331.
- All six gates pass.
- The task is **standard** for the generic count/sum baseline; the mean MPNN is
  a challenge diagnostic.

This resolves the main caveat of `factory-v0.9`: the bottleneck is learnable by
a generic relational model when the training distribution contains a merge
family. It does **not** replace the `factory-v0.7` zero-shot challenge.

## Evidence

Formal runner, 2026-11-29:

```bash
.venv/bin/python -m fabline benchmark-v10 --out results/factory-v0.10
.venv/bin/python -m fabline benchmark-v10 --out results/factory-v0.10 \
  --check-expected benchmarks/factory-v0.10/expected/summary.json
```

The contract check reports **0 mismatches**.

| Model | Base R² | Held-out R² | Held-out MAE | Relative MAE |
|---|---:|---:|---:|---:|
| Count/sum MPNN | 0.997 | **0.489** | **1.419** | **0.051** |
| Queue-linear | — | −0.046 | 2.469 | 0.089 |
| Raw queue reference | — | −2.114 | 3.631 | 0.131 |
| Mean MPNN | 0.999 | −12.645 | 9.153 | 0.331 |

Gates:

| Gate | Result |
|---|---|
| H1 base skill | pass |
| H2 generic held-out | pass, 0.051 |
| H3 model ordering | pass |
| H4 no queue formula | pass |
| H5 no seed leakage | pass |
| H6 metrics complete | pass |

## Why standard

The generic count/sum MPNN clears the held-out relative-MAE gate and beats the
mean-aggregation MPNN by a wide margin without the queue formula. The task is
standard for the generic relational baseline. The held-out 2:1 ratio is between
the 1:1 base and the 3:1 training merge, so this is **compositional
interpolation**, not zero-shot extrapolation.

## Freeze gates

- [x] Default world hash and v0.1–v0.9 assets unchanged.
- [x] H1–H6 pass on the formal block.
- [x] Queue-linear/reference metrics are deterministic and checked.
- [x] Torch count/mean scores are recorded but not compared exactly.
- [x] Expected summary checked in; no timing fields.
- [x] Expected-summary check: **0 mismatches**.
- [x] Runner and check command documented.
- [x] Task card, spec, ADR, and RFC agree.
- [x] Public/private export matches.
- [x] Tag-triggered `factory-v0.10` check exists and passes.

## Risks

- The held-out ratio is interpolation; zero-shot remains a challenge in
  `factory-v0.7`.
- The merge topologies are fixed templates; random merge grammars are future
  work.
- The count model is a generic relational baseline, not a full architecture
  search; graph transformer/DeepSets variants are open.
- Torch metrics vary across runners; the expected check is contract-based.
- The benchmark version and package release differ (0.10.0 vs 0.11.0), as with
  earlier delayed tiers.
