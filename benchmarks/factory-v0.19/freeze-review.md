# `factory-v0.19` freeze review

- **Status:** frozen as `factory-v0.19` (causal-hidden-node tier; hidden-node
  identity **standard** under the 0135 count-aware decoder)
- **Version:** 0.19.0
- **Package release:** pending (0.20.0)
- **Date:** 2026-12-01
- **Scope:** unknown-count hidden-node identity recovery with disjoint child sets
- **Related:** [card](card.md), [spec](spec.md), experiments 0134/0135,
  ADR 0057
- **Predecessor:** `factory-v0.18` and earlier benchmarks remain immutable

## Decision summary

`factory-v0.19` freezes one **hidden-node identity recovery** task:

- 10 observed nodes; 45 candidate pairs;
- train 2 hidden nodes, validation 3, test 4;
- disjoint child sets; 16 interventions; per-intervention N(0,1) hidden state;
- pair features + correlation; combined logistic/GBDT/MLP baselines;
- spectral count estimate + threshold membership decoder;
- ARI, hidden-count accuracy, edge F1, exact identity, pair AP.

The 0134 threshold decoder is a **challenge** (ARI 0.756, exact 0.263, count
0.313). The 0135 count-aware decoder passes all nine gates: combined MLP hybrid
**0.872 ARI / 0.613 count / 0.871 edge F1 / 0.550 exact**, with threshold
0.776/0.287/0.740/0.263 and oracle-k 0.874/0.625/0.874/0.562. Frozen as
**standard** under the 0135 decoder; no gate is lowered.

## Evidence

Formal runner, 2026-12-01:

```bash
.venv/bin/python -m fabline benchmark-v19 --out results/factory-v0.19
.venv/bin/python -m fabline benchmark-v19 --out results/factory-v0.19 \
  --check-expected benchmarks/factory-v0.19/expected/summary.json
```

The expected-summary check reports **0 mismatches**.

| Model | Hybrid ARI | Count | Edge F1 | Exact |
|---|---:|---:|---:|---:|
| correlation | 0.816 | 0.562 | 0.840 | 0.350 |
| combined logistic | 0.858 | 0.637 | 0.871 | 0.500 |
| combined GBDT | 0.826 | 0.500 | 0.822 | 0.412 |
| combined MLP | **0.872** | **0.613** | **0.871** | **0.550** |
| oracle-k MLP | 0.874 | 0.625 | 0.874 | 0.562 |

Gates:

| Gate | Result |
|---|---|
| H1 hidden count | pass, 0.613 |
| H2 identity recovery | pass, 0.872 |
| H3 edge F1 | pass, 0.871 |
| H4 exact identity | pass, 0.550 |
| H5 count gain | pass |
| H6 exact gain | pass |
| H7 combined gain | pass, +0.056 |
| H8 oracle-k retention | pass |
| H9 replay/hash | pass |

## Why standard

The 0135 decoder resolves the 0134 hidden-count bottleneck: count accuracy
0.313 → 0.613 and exact identity 0.263 → 0.550, while preserving ARI and edge
F1. Correlation is a strong baseline but combined MLP adds +0.056 ARI. The
oracle-k gap is small (0.613 vs 0.625 count; 0.550 vs 0.562 exact).

## Freeze gates

- [x] Default world hash and v0.1–v0.18 assets unchanged.
- [x] H1–H9 pass.
- [x] Expected check 0 mismatches.
- [x] Runner/check documented.
- [x] Task card, spec, ADR, and experiments agree.
- [x] Public/private export matches.
- [ ] Package release 0.20.0 and tag-triggered check (pending owner release).

## Risks

- The standard is decoder-specific; the threshold decoder remains a challenge.
- Disjoint child sets only; overlapping children and hidden-hidden edges are out
  of scope.
- Known observed node set; hidden count is 2/3/4 by split.
- Hand-crafted pair features and standard classifiers.
- One held-out topology family.
- Task layer is not canonical world state.
- Benchmark version (0.19.0) and package release (0.20.0) differ; the package
  release is not cut yet.
