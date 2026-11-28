# `factory-v0.7` freeze review

- **Status:** frozen as `factory-v0.7` (spatial tier; path-shift standard,
  merge-topology challenge)
- **Version:** 0.7.0
- **Package release:** 0.9.0
- **Date:** 2026-11-29
- **Scope:** 0.8.0 spatial grammar, redesigned after the 0099 H2 failure
- **Related:** [card](card.md), [spec](spec.md), RFC 0033, ADR 0044,
  experiment 0102
- **Predecessor:** `factory-v0.8` and earlier benchmarks remain immutable

## Decision summary

`factory-v0.7` freezes **two independent spatial tasks**:

- `path-shift` is **standard**: the entity MPNN retains R² 0.988 on bent and
  wall-gap layouts while the CNN drops 0.140.
- `merge-topology` is a **challenge**: all current learned models miss the new
  shared-furnace/shared-assembler bottlenecks. The best learned mean shift R² is
  −86.5; the queueing reference reaches max relative MAE 0.131 and shows the
  task is solvable.

The 0099 large/random shifts were replaced because they kept the same
straight-line production graph and did not create a real OOD gap. The new shifts
target geometry and topology separately.

## Evidence

Formal runner, 2026-11-29:

```bash
.venv/bin/python -m fabline spatial-v07 --out results/factory-v0.7
.venv/bin/python -m fabline spatial-v07 --out results/factory-v0.7 \
  --check-expected benchmarks/factory-v0.7/expected/summary.json
```

The expected-summary check reports **0 mismatches**.

The check is contract-based. It pins the gates, dataset/seed counts, and the
deterministic queueing reference. CNN/MPNN scores are hardware-sensitive even at
a fixed Torch version and seed; they are recorded in the card/report, not
compared exactly. The v0.9.2 package patch introduced this check fix.

### Path shift (standard)

| Model | Base R² | Bend R² | Wall R² | Mean shift R² |
|---|---:|---:|---:|---:|
| CNN | 0.973 | 0.830 | 0.835 | 0.832 |
| Entity MPNN | 1.000 | 0.987 | 0.989 | 0.988 |
| Best tabular | — | — | — | 0.423 |

Gates: H1 base skill pass; H2 CNN path gap **0.140** pass; H3 MPNN retention
**0.988** pass; H4 model ordering pass; H5/H6 pass.

### Merge topology (challenge)

| Model | Base R² | Shared furnace R² | Shared assembler R² |
|---|---:|---:|---:|
| CNN | 0.973 | −120.6 | −100.4 |
| Entity MPNN | 1.000 | −116.1 | −56.8 |
| Best tabular | — | — | −89.1 mean |

- Best learned mean shift R²: **−86.5**.
- Queueing reference max relative MAE: **0.131**.
- H1 base skill, H2 topology gap, H3 leakage, H4 queue reference, H5 metrics:
  all pass.
- Challenge because the learned models are far below 0.50 on the shift.

## Why challenge

The merge task is a real boundary, not a tuning failure. The target is
per-miner throughput; the shared-furnace merge drops steady-state per-miner
output by roughly half. The CNN sees local grid patterns, the mean-aggregation
MPNN cannot infer the doubled input at a furnace, and the tabular models cannot
extrapolate the bottleneck from straight-line data. A sum/count-aware relational
model or a queueing-aware baseline is the next method question. H2 and the
learned gate are not lowered.

## Why path-shift is standard

The path task changes geometry, not the production graph. The entity MPNN sees
the push-edge graph directly and retains 0.988 R²; the CNN loses 0.140. The best
tabular model reaches 0.423 mean shift R². This is a clean model-family
separation and a positive spatial generalization result.

## Freeze gates

- [x] Default world hash and v0.1–v0.8 assets unchanged.
- [x] Path H1–H6 pass; task is standard.
- [x] Merge H1–H5 pass; learned failure is reported; task is challenge.
- [x] Expected summary checked in; no timing fields.
- [x] Expected-summary check: **0 mismatches**.
- [x] Runner and check command documented.
- [x] Task cards, spec, ADR, and RFC agree on the two independent tasks.
- [x] Public/private export matches the frozen tree.
- [x] Tag-triggered `factory-v0.7` check exists and passes.

## Risks

- The merge R² is extreme because the shift target has low variance and the
  models have a large mean bias; MAE and relative MAE are reported alongside.
- The queueing reference ignores transients; it is a headroom check, not a
  headline model.
- The MPNN is mean-aggregation; sum/count-aware models are untested.
- The path shift is geometry, not topology; do not overread it as a merge
  result.
- The benchmark version predates the package release because the fault tier
  shipped first; the tiers are independent.
- The spatial tier does not mix layout and belief state.
