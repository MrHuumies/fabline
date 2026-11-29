# Benchmark card — factory-v0.14

- **Status:** frozen; causal-edge-recovery tier; **standard**
- **Version:** 0.14.0
- **Package release:** 0.15.0
- **Date:** 2026-11-29
- **World:** task-layer causal graph; default factory world unchanged
- **Plan:** `edge-recovery-v0.14`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-v14 --out results/factory-v0.14`
- **Check:** `python -m fabline benchmark-v14 --out results/factory-v0.14 --check-expected benchmarks/factory-v0.14/expected/summary.json`
- **Predecessor:** `factory-v0.13` and earlier benchmarks remain immutable

## What is frozen

One **edge-recovery** task:

| Task | Kind | Status | Observation | Label |
|---|---|---|---|---|
| edge-recovery | causal / link prediction | **standard** | 16 intervention response vectors on 10 nodes | 45 candidate directed edges |

A directed acyclic graph is hidden. Interventions on individual nodes propagate
forward; the model sees the noisy all-node response matrix and must recover
which direct edges exist. Train and test use different topology families.

## Formal result

Train families 0/1 (80 graphs each, seeds 75000/76000); validation family 2
(40, 77000); test family 3 (80, 79000). 12,600 candidate pairs; positive rate
0.320.

| Model | Val AUROC | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|---:|
| prior | — | 0.500 | 0.344 | 0.656 | 0.025 |
| correlation | — | 0.874 | 0.784 | 0.756 | 0.075 |
| logistic | **0.936** | **0.914** | **0.835** | **0.828** | **0.035** |
| gbdt | 0.932 | 0.910 | 0.822 | 0.813 | 0.085 |
| mlp | 0.936 | 0.915 | 0.833 | 0.825 | 0.036 |

Selected: logistic (validation AUROC).

Gates:

| Gate | Result |
|---|---|
| H1 task validity | **pass**, correlation AUROC 0.874 |
| H2 learned recovery | **pass**, 0.914 |
| H3 precision | **pass**, AP 0.835 |
| H4 calibration | **pass**, ECE 0.035 |
| H5 replay | pass |
| H6 frozen hash | pass |

## Why standard

All six gates pass. The scripted intervention contrast already recovers edges
at AUROC 0.874 / AP 0.784; logistic improves to AUROC 0.914 / AP 0.835 with
calibrated probabilities (ECE 0.035). The task is a clean edge-recovery
diagnostic on a held-out topology.

The learned gain over correlation is real but modest: +0.040 AUROC and +0.051
AP. The correlation baseline is reported and is strong.

## Baselines

- Prior: train positive edge rate.
- Correlation: `on_mean − off_mean` intervention contrast.
- Logistic: logistic regression on pair features.
- GBDT: histogram gradient boosting.
- MLP: 64-unit MLP.
- Model selection uses validation AUROC; gates use the selected model on test.

## Caveats

- Direct-edge recovery on a known node set; no latent variables or unknown
  variables.
- Interventions are sampled, not chosen adaptively.
- Hand-crafted pairwise response features, not an end-to-end causal discovery
  model.
- One held-out topology family; topology diversity is limited.
- The correlation baseline is strong; the learned gain is modest.
- The task layer is not canonical world state.
- The default world hash gate is a non-interference check.

## Changelog

- 2026-11-29 — edge-recovery standard freeze.
