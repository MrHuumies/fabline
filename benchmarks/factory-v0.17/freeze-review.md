# `factory-v0.17` freeze review

- **Status:** frozen as `factory-v0.17` (causal-latent-edge tier;
  latent-edge **standard**)
- **Version:** 0.17.0
- **Package release:** 0.18.0
- **Date:** 2026-11-29
- **Scope:** pair-level latent-edge recovery with two hidden confounders
- **Related:** [card](card.md), [spec](spec.md), experiment 0112, RFC 0039,
  ADR 0053
- **Predecessor:** `factory-v0.16` and earlier benchmarks remain immutable

## Decision summary

`factory-v0.17` freezes one **latent-edge recovery** task:

- 10 observed nodes; 45 candidate pairs;
- two hidden confounders, three observed children each;
- per-intervention N(0, 1) confounder state;
- 24 interventions; label is the latent-edge mask;
- prior, correlation, intervention-only, and combined baselines.

The formal block passes all seven gates. Correlation is **0.918 AUROC / 0.680
AP**; intervention-only GBDT is **0.875 / 0.431**; combined GBDT is **0.975 /
0.911 / 0.018 ECE**. Frozen as **standard**; H2–H5 are not lowered.

## Evidence

Formal runner, 2026-11-29:

```bash
.venv/bin/python -m fabline benchmark-v17 --out results/factory-v0.17
.venv/bin/python -m fabline benchmark-v17 --out results/factory-v0.17 \
  --check-expected benchmarks/factory-v0.17/expected/summary.json
```

The expected-summary check reports **0 mismatches**.

| Model | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|
| prior | 0.500 | 0.124 | 0.876 | 0.003 |
| correlation | 0.918 | 0.680 | 0.893 | 0.113 |
| intervention_gbdt | 0.875 | 0.431 | 0.876 | 0.038 |
| combined_logistic | 0.956 | 0.845 | 0.946 | 0.011 |
| combined_gbdt | **0.975** | **0.911** | **0.963** | **0.018** |
| combined_mlp | 0.967 | 0.895 | 0.959 | 0.007 |

Gates:

| Gate | Result |
|---|---|
| H1 task validity | pass, 0.918 |
| H2 combined gain | pass, +0.057 |
| H3 latent recovery | pass, 0.975 |
| H4 precision | pass, 0.911 |
| H5 calibration | pass, 0.018 |
| H6 replay | pass |
| H7 frozen hash | pass |

## Why standard

The task is valid: correlation detects latent pairs but is imprecise, and
intervention features alone miss most of them. The combination is the mechanism:
AP rises from 0.431 (intervention-only) and 0.680 (correlation) to 0.911
(combined). The combined GBDT clears the 0.90/0.75 gates and is calibrated.

## Calibration note

The pilot combined GBDT was **0.968 AUROC / 0.903 AP**; the formal block is
**0.975 / 0.911**. The pilot held; no post-hoc tuning was done.

## Freeze gates

- [x] Default world hash and v0.1–v0.16 assets unchanged.
- [x] H1–H7 pass.
- [x] Expected check 0 mismatches.
- [x] Runner/check documented.
- [x] Task card, spec, ADR, RFC, and experiment agree.
- [x] Public/private export matches.
- [ ] Tag-triggered `factory-v0.17` check exists and passes.

## Risks

- Pair-level latent-edge recovery, not full latent-graph recovery.
- Known observed node set; no unknown nodes.
- Fixed intervention sample; adaptive selection is 0110.
- Hand-crafted features and standard classifiers.
- One held-out topology family.
- Task layer is not canonical world state.
- Benchmark version (0.17.0) and package release (0.18.0) differ.
