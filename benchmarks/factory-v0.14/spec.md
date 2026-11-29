# factory-v0.14 benchmark specification

- **Status:** frozen; causal-edge-recovery tier; **standard**
- **Version:** 0.14.0
- **Package release:** 0.15.0
- **Date:** 2026-11-29
- **World:** task-layer causal graph; default factory world unchanged
- **Plan:** `edge-recovery-v0.14`
- **Runner:** `python -m fabline benchmark-v14`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.13` and earlier benchmarks remain immutable

## Purpose

`factory-v0.14` tests **direct-edge recovery from intervention responses**. A
directed acyclic graph is hidden. The task samples 16 interventions, propagates
each response forward, and observes a noisy all-node response matrix. The model
must predict which of the 45 candidate directed pairs are actual edges. Train
and test use different topology families, so graph recovery is tested on unseen
structure.

This is direct-edge recovery on a known node set with sampled interventions. It
is not full causal discovery with latent variables, and interventions are not
chosen adaptively.

## Contract

- **Graph:** 10 nodes; 45 candidate directed pairs `(u, v)` with `u < v`;
  hidden DAG from the 0108 families:
  - 0 layered 3-3-4;
  - 1 chain with skip edges;
  - 2 two-hub branch;
  - 3 random DAG (held out).
- **Interventions:** 16 per graph; every node once plus six random repeats.
- **Propagation:** source severity 1.0; child severity = max(parent ×
  transmittance); transmittance 0.65–0.98.
- **Observation:** all-node severity + N(0, 0.05), clipped to [0, 1]; graph
  hidden.
- **Pair features:** response of `v` when `u` is intervened vs not (mean, max,
  std), reverse response, contrasts, and sums.
- **Label:** 1 if the direct edge `u → v` exists.
- **Split:** train families 0/1; validation 2; test 3. Seed ranges are disjoint.
- **Metrics:** AUROC, AP, accuracy, balanced accuracy, macro-F1, ECE, Brier.
- **Determinism:** same config reproduces the data digest; default world hash
  unchanged.

## Baselines

| Baseline | Rule |
|---|---|
| prior | train positive edge rate |
| correlation | `on_mean − off_mean` intervention contrast |
| logistic | logistic regression on pair features |
| gbdt | histogram gradient boosting |
| mlp | 64-unit MLP |

Learned models select on validation AUROC; gates use the selected model on
test.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | correlation test AUROC ≥0.60 |
| H2 learned recovery | selected test AUROC ≥0.75 |
| H3 precision | selected test AP ≥0.60 |
| H4 calibration | selected test ECE ≤0.10 |
| H5 replay | same config reproduces the data digest |
| H6 frozen hash | default world hash unchanged |

## Expected result

Formal block, 2026-11-29; train 75000/76000, val 77000, test 79000; 80 graphs
per train family, 40 val, 80 test; 16 interventions; 12,600 candidate pairs.

| Model | Val AUROC | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|---:|
| prior | — | 0.500 | 0.344 | 0.656 | 0.025 |
| correlation | — | 0.874 | 0.784 | 0.756 | 0.075 |
| logistic | **0.936** | **0.914** | **0.835** | **0.828** | **0.035** |
| gbdt | 0.932 | 0.910 | 0.822 | 0.813 | 0.085 |
| mlp | 0.936 | 0.915 | 0.833 | 0.825 | 0.036 |

Selected: logistic.

| Gate | Result |
|---|---|
| H1 task validity | pass, 0.874 |
| H2 learned recovery | pass, 0.914 |
| H3 precision | pass, 0.835 |
| H4 calibration | pass, 0.035 |
| H5 replay | pass |
| H6 frozen hash | pass |

Expected-summary check: **0 mismatches**.

## Scope cuts

- Direct-edge recovery on a known node set; no latent variables or unknown
  variables.
- Sampled interventions, not adaptive intervention selection.
- Hand-crafted pairwise response features, not an end-to-end causal discovery
  model.
- One held-out topology family; topology diversity is limited.
- Task-layer graph only; no new factory entities or fault mechanics.
- No POMDP, spatial, or composition coupling.

## Version history

- 2026-11-29 — edge-recovery standard freeze.
