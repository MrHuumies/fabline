# `factory-v0.14` freeze review

- **Status:** frozen as `factory-v0.14` (causal-edge-recovery tier;
  edge-recovery **standard**)
- **Version:** 0.14.0
- **Package release:** 0.15.0
- **Date:** 2026-11-29
- **Scope:** direct-edge recovery from sampled intervention responses
- **Related:** [card](card.md), [spec](spec.md), experiment 0109, RFC 0036,
  ADR 0050
- **Predecessor:** `factory-v0.13` and earlier benchmarks remain immutable

## Decision summary

`factory-v0.14` freezes one **edge-recovery** task:

- 10 nodes; 45 candidate directed pairs;
- hidden DAG from the 0108 topology families;
- 16 sampled interventions; all-node noisy response matrix;
- pairwise intervention-response features;
- prior, correlation, logistic, GBDT, and MLP baselines.

The formal block passes all six gates. The correlation baseline reaches AUROC
**0.874** / AP **0.784**; the selected logistic model reaches AUROC **0.914** /
AP **0.835** with ECE **0.035**. Frozen as **standard**; H2–H4 are not lowered.

## Evidence

Formal runner, 2026-11-29:

```bash
.venv/bin/python -m fabline benchmark-v14 --out results/factory-v0.14
.venv/bin/python -m fabline benchmark-v14 --out results/factory-v0.14 \
  --check-expected benchmarks/factory-v0.14/expected/summary.json
```

The expected-summary check reports **0 mismatches**.

| Model | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|
| prior | 0.500 | 0.344 | 0.656 | 0.025 |
| correlation | 0.874 | 0.784 | 0.756 | 0.075 |
| logistic | **0.914** | **0.835** | **0.828** | **0.035** |
| gbdt | 0.910 | 0.822 | 0.813 | 0.085 |
| mlp | 0.915 | 0.833 | 0.825 | 0.036 |

Gates:

| Gate | Result |
|---|---|
| H1 task validity | pass, 0.874 |
| H2 learned recovery | pass, 0.914 |
| H3 precision | pass, 0.835 |
| H4 calibration | pass, 0.035 |
| H5 replay | pass |
| H6 frozen hash | pass |

## Why standard

The task is valid: the scripted intervention contrast recovers edges at AUROC
0.874, and the selected learned model improves to 0.914 with AP 0.835 and
calibrated probabilities. The prior is 0.500 AUROC / 0.344 AP.

The learned gain over correlation is modest (+0.040 AUROC, +0.051 AP), but the
task is a clean causal diagnostic on a held-out topology. The standard label is
based on the registered gates, not on a claim that the learned model is far
ahead of the correlation baseline.

## Calibration note

The pilot logistic model was AUROC **0.910** / AP **0.829**; the formal block is
**0.914** / **0.835**. The pilot held; no post-hoc tuning was done.

## Freeze gates

- [x] Default world hash and v0.1–v0.13 assets unchanged.
- [x] H1–H6 pass.
- [x] Expected check 0 mismatches.
- [x] Runner/check documented.
- [x] Task card, spec, ADR, RFC, and experiment agree.
- [x] Public/private export matches.
- [ ] Tag-triggered `factory-v0.14` check exists and passes.

## Risks

- Direct-edge recovery on a known node set; no latent variables.
- Interventions are sampled, not adaptive.
- Correlation baseline is strong; learned gain is modest.
- Hand-crafted pairwise features, not an end-to-end causal discovery model.
- One held-out topology family.
- Task layer is not canonical world state.
- Benchmark version (0.14.0) and package release (0.15.0) differ.
