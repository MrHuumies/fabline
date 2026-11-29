# `factory-v0.18` freeze review

- **Status:** frozen as `factory-v0.18` (causal-latent-cluster tier;
  latent-cluster **standard**)
- **Version:** 0.18.0
- **Package release:** 0.19.0
- **Date:** 2026-11-30
- **Scope:** two-group latent-cluster recovery with two disjoint hidden confounders
- **Related:** [card](card.md), [spec](spec.md), experiment 0113, RFC 0040,
  ADR 0054
- **Predecessor:** `factory-v0.17` and earlier benchmarks remain immutable

## Decision summary

`factory-v0.18` freezes one **latent-cluster recovery** task:

- 10 observed nodes; 45 candidate pairs;
- two disjoint hidden confounders, three observed children each;
- 16 interventions; per-intervention N(0, 1) confounder state;
- pair-level same-cluster labels; top-6 clustering;
- ARI and exact two-group recovery;
- prior, correlation, intervention-only, and combined baselines.

The formal block passes all eight gates. Correlation ARI is **0.764** / exact
**0.725**; combined MLP is **0.852 ARI / 0.8125 exact / 0.948 pair AP / 0.005
ECE**. Frozen as **standard**; H2–H6 are not lowered.

## Evidence

Formal runner, 2026-11-30:

```bash
.venv/bin/python -m fabline benchmark-v18 --out results/factory-v0.18
.venv/bin/python -m fabline benchmark-v18 --out results/factory-v0.18 \
  --check-expected benchmarks/factory-v0.18/expected/summary.json
```

The expected-summary check reports **0 mismatches**.

| Model | Test ARI | Exact | Pair AUROC | Pair AP | Pair ECE |
|---|---:|---:|---:|---:|---:|
| prior | 0.000 | 0.000 | 0.500 | 0.133 | 0.000 |
| correlation | 0.764 | 0.725 | 0.978 | 0.894 | 0.142 |
| intervention_gbdt | 0.250 | 0.000 | 0.775 | 0.286 | 0.046 |
| combined_logistic | 0.834 | 0.800 | 0.987 | 0.940 | 0.019 |
| combined_gbdt | 0.830 | 0.762 | 0.990 | 0.952 | 0.015 |
| combined_mlp | **0.852** | **0.8125** | **0.989** | **0.948** | **0.005** |

Gates:

| Gate | Result |
|---|---|
| H1 task validity | pass, 0.764 |
| H2 combined gain | pass, +0.088 |
| H3 cluster recovery | pass, 0.852 |
| H4 exact groups | pass, 0.8125 |
| H5 pair precision | pass, 0.948 |
| H6 calibration | pass, 0.005 |
| H7 replay | pass |
| H8 frozen hash | pass |

## Why standard

The task is valid: correlation recovers a substantial partition but attaches
stray nodes (exact 0.725, ECE 0.142). Intervention features alone are weak for
clustering. The combined MLP raises ARI to 0.852, exact to 0.8125, and pair AP
to 0.948 while staying calibrated.

## Calibration note

The pilot combined MLP was **0.839 ARI / 0.825 exact**; the formal block is
**0.852 / 0.8125**. The pilot held; no post-hoc tuning was done.

## Freeze gates

- [x] Default world hash and v0.1–v0.17 assets unchanged.
- [x] H1–H8 pass.
- [x] Expected check 0 mismatches.
- [x] Runner/check documented.
- [x] Task card, spec, ADR, RFC, and experiment agree.
- [x] Public/private export matches.
- [ ] Tag-triggered `factory-v0.18` check exists and passes.

## Risks

- Cluster-level latent-structure recovery, not hidden-node identity recovery.
- Exact recovery ignores singleton attachments by design.
- Known observed node set; no unknown nodes.
- Fixed intervention sample; adaptive selection is 0110.
- Hand-crafted features and standard classifiers.
- One held-out topology family.
- Task layer is not canonical world state.
- Benchmark version (0.18.0) and package release (0.19.0) differ.
