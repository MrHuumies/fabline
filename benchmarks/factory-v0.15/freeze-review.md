# `factory-v0.15` freeze review

- **Status:** frozen as `factory-v0.15` (causal-active-intervention tier;
  active intervention **standard**)
- **Version:** 0.15.0
- **Package release:** 0.16.0
- **Date:** 2026-11-29
- **Scope:** adaptive intervention selection for edge recovery
- **Related:** [card](card.md), [spec](spec.md), experiment 0110, RFC 0037,
  ADR 0051
- **Predecessor:** `factory-v0.14` and earlier benchmarks remain immutable

## Decision summary

`factory-v0.15` freezes one **active intervention selection** task:

- 10 nodes; 45 candidate directed pairs;
- hidden DAG from the 0108 families;
- budget 8; sequential selection;
- random, active-low/high/var/uncertainty, and oracle-degree policies;
- logistic edge model per policy.

The formal block passes all seven gates. Active-low reaches **AUROC 0.834** /
**AP 0.776** / **ECE 0.041**, versus random **0.772** / **0.701** and
oracle-degree **0.859** / **0.804**. Frozen as **standard**; H2–H5 are not
lowered.

## Evidence

Formal runner, 2026-11-29:

```bash
.venv/bin/python -m fabline benchmark-v15 --out results/factory-v0.15
.venv/bin/python -m fabline benchmark-v15 --out results/factory-v0.15 \
  --check-expected benchmarks/factory-v0.15/expected/summary.json
```

The expected-summary check reports **0 mismatches**.

| Policy | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|
| random | 0.772 | 0.701 | 0.751 | 0.064 |
| active_low | **0.834** | **0.776** | **0.797** | **0.041** |
| active_high | 0.752 | 0.675 | 0.733 | 0.077 |
| active_var | 0.814 | 0.737 | 0.756 | 0.075 |
| active_uncertainty | 0.749 | 0.648 | 0.733 | 0.074 |
| oracle_degree | 0.859 | 0.804 | 0.815 | 0.026 |

Gates:

| Gate | Result |
|---|---|
| H1 task validity | pass, +0.087 |
| H2 active gain | pass, +0.062 |
| H3 edge recovery | pass, 0.834 |
| H4 precision | pass, 0.776 |
| H5 calibration | pass, 0.041 |
| H6 replay | pass |
| H7 frozen hash | pass |

## Why standard

The task is valid: oracle-degree beats random by +0.087 AUROC. Active-low beats
random by +0.062 AUROC / +0.075 AP at the same budget, clears the 0.75 AUROC
and 0.60 AP gates, and is calibrated. The source counts show the mechanism:
upstream-first selection concentrates interventions on candidate nodes 0–5.

Random is a strong baseline because 8 of 10 nodes already observe most of the
graph. The gain is modest but consistent with the pilot.

## Calibration note

The pilot active-low test AUROC was **0.833** / AP **0.772**; the formal block
is **0.834** / **0.776**. The pilot held; no post-hoc tuning was done.

## Freeze gates

- [x] Default world hash and v0.1–v0.14 assets unchanged.
- [x] H1–H7 pass.
- [x] Expected check 0 mismatches.
- [x] Runner/check documented.
- [x] Task card, spec, ADR, RFC, and experiment agree.
- [x] Public/private export matches.
- [ ] Tag-triggered `factory-v0.15` check exists and passes.

## Risks

- Active selection on a known node set; no latent variables.
- Random is a strong baseline; the active gain is modest.
- Scripted acquisition policies; no full learned selection policy.
- Hand-crafted features and logistic edge model.
- One held-out topology family.
- Task layer is not canonical world state.
- Benchmark version (0.15.0) and package release (0.16.0) differ.
