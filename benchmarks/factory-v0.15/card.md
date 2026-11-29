# Benchmark card — factory-v0.15

- **Status:** frozen; causal-active-intervention tier; **standard**
- **Version:** 0.15.0
- **Package release:** 0.16.0
- **Date:** 2026-11-29
- **World:** task-layer causal graph; default factory world unchanged
- **Plan:** `active-intervention-v0.15`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-v15 --out results/factory-v0.15`
- **Check:** `python -m fabline benchmark-v15 --out results/factory-v0.15 --check-expected benchmarks/factory-v0.15/expected/summary.json`
- **Predecessor:** `factory-v0.14` and earlier benchmarks remain immutable

## What is frozen

One **adaptive intervention selection** task:

| Task | Kind | Status | Observation | Label |
|---|---|---|---|---|
| active-intervention | causal / active selection | **standard** | 8 sequential intervention responses on 10 nodes | 45 candidate directed edges |

A hidden DAG must be recovered under a budget of 8 interventions. The policy
chooses the next node from the responses observed so far; a logistic edge model
recovers direct edges. Train and test use different topology families.

## Formal result

Train families 0/1 (80 graphs each, seeds 85000/86000); validation family 2
(40, 87000); test family 3 (80, 89000). 12,600 candidate pairs; positive rate
0.319.

| Policy | Val AUROC | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|---:|
| random | 0.812 | 0.772 | 0.701 | 0.751 | 0.064 |
| active_low | **0.902** | **0.834** | **0.776** | **0.797** | **0.041** |
| active_high | 0.845 | 0.752 | 0.675 | 0.733 | 0.077 |
| active_var | 0.847 | 0.814 | 0.737 | 0.756 | 0.075 |
| active_uncertainty | 0.849 | 0.749 | 0.648 | 0.733 | 0.074 |
| oracle_degree | **0.932** | **0.859** | **0.804** | 0.815 | 0.026 |

Selected: active-low.

Gates:

| Gate | Result |
|---|---|
| H1 task validity | **pass**, oracle +0.087 over random |
| H2 active gain | **pass**, +0.062 over random |
| H3 edge recovery | **pass**, 0.834 |
| H4 precision | **pass**, AP 0.776 |
| H5 calibration | **pass**, ECE 0.041 |
| H6 replay | pass |
| H7 frozen hash | pass |

## Why standard

All seven gates pass. Active-low beats a random subset by +0.062 AUROC and
+0.075 AP at the same budget, and reaches 97% of the oracle-degree AUROC. The
source counts show the mechanism: active-low intervenes mostly on upstream
candidate nodes; random spreads evenly across all nodes.

The active-high and active-uncertainty controls are at or below random on test.
The useful signal is upstream-first selection, not generic uncertainty.

## Baselines

- Random subset of 8 nodes.
- Active-low: lowest observed mean response (upstream-first).
- Active-high: highest observed mean response.
- Active-var: highest response variance.
- Active-uncertainty: logistic acquisition model on pair entropy.
- Oracle-degree: true out-degree top 8.
- Logistic edge model per policy; selection on validation AUROC.

## Caveats

- Active selection on a known node set; no latent/unknown variables.
- Random is a strong baseline; the active gain is modest.
- Scripted policies; no full learned acquisition policy.
- Hand-crafted pair features and a logistic edge model, not an end-to-end GNN.
- One held-out topology family; topology diversity is limited.
- The task layer is not canonical world state.
- The default world hash gate is a non-interference check.

## Changelog

- 2026-11-29 — active-intervention standard freeze.
