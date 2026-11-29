# `factory-v0.16` freeze review

- **Status:** frozen as `factory-v0.16` (causal-latent-confounder tier;
  latent-confounder **standard**)
- **Version:** 0.16.0
- **Package release:** 0.17.0
- **Date:** 2026-11-29
- **Scope:** confounder-robust edge recovery with two hidden confounders
- **Related:** [card](card.md), [spec](spec.md), experiment 0111, RFC 0038,
  ADR 0052
- **Predecessor:** `factory-v0.15` and earlier benchmarks remain immutable

## Decision summary

`factory-v0.16` freezes one **latent-confounder robustness** task:

- 10 observed nodes; 45 candidate pairs;
- two hidden confounders, three observed children each;
- per-intervention N(0, 1) confounder state;
- 24 interventions; labels are observed direct edges only;
- prior, correlation, logistic, GBDT, and MLP baselines.

The formal block passes all six gates. Correlation is fooled (AUROC **0.510** /
AP **0.324**); selected GBDT reaches AUROC **0.800** / AP **0.681** / ECE
**0.091**. Frozen as **standard**; H2–H4 are not lowered.

## Evidence

Formal runner, 2026-11-29:

```bash
.venv/bin/python -m fabline benchmark-v16 --out results/factory-v0.16
.venv/bin/python -m fabline benchmark-v16 --out results/factory-v0.16 \
  --check-expected benchmarks/factory-v0.16/expected/summary.json
```

The expected-summary check reports **0 mismatches**.

| Model | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|
| prior | 0.500 | 0.335 | 0.665 | 0.021 |
| correlation | 0.510 | 0.324 | 0.594 | 0.184 |
| logistic | 0.780 | 0.632 | 0.728 | 0.050 |
| gbdt | **0.800** | **0.681** | **0.749** | **0.091** |
| mlp | 0.801 | 0.672 | 0.739 | 0.058 |

Gates:

| Gate | Result |
|---|---|
| H1 confounder signal | pass, 0.416 |
| H2 latent-robust recovery | pass, 0.800 |
| H3 precision | pass, 0.681 |
| H4 calibration | pass, 0.091 |
| H5 replay | pass |
| H6 frozen hash | pass |

## Why standard

The task is valid: confounded non-edges have a correlation of 0.62 vs 0.20 for
ordinary non-edges, so the correlation baseline is at chance. The intervention
models recover observed edges at 0.800 AUROC / 0.681 AP and stay calibrated
enough to clear the 0.10 ECE gate.

The GBDT calibration is close to the gate (0.091); the MLP is slightly better on
test AUROC (0.801) and ECE (0.058), but the validation selection chooses GBDT.
Both are reported.

## Calibration note

The pilot selected MLP at 0.793/0.668; the formal selects GBDT at 0.800/0.681.
The pilot held.

## Freeze gates

- [x] Default world hash and v0.1–v0.15 assets unchanged.
- [x] H1–H6 pass.
- [x] Expected check 0 mismatches.
- [x] Runner/check documented.
- [x] Task card, spec, ADR, RFC, and experiment agree.
- [x] Public/private export matches.
- [ ] Tag-triggered `factory-v0.16` check exists and passes.

## Risks

- Confounder-robust edge recovery, not latent-structure recovery.
- Known observed node set; no unknown nodes.
- Fixed intervention sample; adaptive selection is 0110.
- GBDT ECE 0.091 is close to the gate.
- One held-out topology family.
- Task layer is not canonical world state.
- Benchmark version (0.16.0) and package release (0.17.0) differ.
