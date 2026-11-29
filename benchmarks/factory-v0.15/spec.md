# factory-v0.15 benchmark specification

- **Status:** frozen; causal-active-intervention tier; **standard**
- **Version:** 0.15.0
- **Package release:** 0.16.0
- **Date:** 2026-11-29
- **World:** task-layer causal graph; default factory world unchanged
- **Plan:** `active-intervention-v0.15`
- **Runner:** `python -m fabline benchmark-v15`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.14` and earlier benchmarks remain immutable

## Purpose

`factory-v0.15` tests **adaptive intervention selection for edge recovery**. A
hidden DAG must be recovered under a budget of 8 interventions. The policy
chooses which node to intervene on next; a logistic edge model recovers direct
edges from the selected response matrix. The question is whether active
selection beats a random subset at the same budget.

This is active selection on a known node set. It is not full adaptive causal
discovery with latent variables.

## Contract

- **Graph:** 10 nodes; 45 candidate directed pairs `(u, v)` with `u < v`;
  hidden DAG from the 0108 families.
- **Budget:** 8 sequential interventions; one node per step.
- **Observation:** all-node severity + N(0, 0.05), clipped to [0, 1]; graph
  hidden.
- **Policies:**
  - random subset of 8;
  - active-low: lowest observed mean response (upstream-first);
  - active-high: highest observed mean response;
  - active-var: highest response variance;
  - active-uncertainty: logistic acquisition model, most uncertain pairs;
  - oracle-degree: true out-degree top 8.
- **Pair features / label:** as in 0109.
- **Split:** train families 0/1; validation 2; test 3. Seed ranges are disjoint.
- **Metrics:** AUROC, AP, accuracy, balanced accuracy, macro-F1, ECE, Brier.
- **Determinism:** all policy digests reproduce; default world hash unchanged.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | oracle-degree test AUROC ≥ random +0.05 |
| H2 active gain | best active test AUROC ≥ random +0.03 |
| H3 edge recovery | best active test AUROC ≥0.75 |
| H4 precision | best active test AP ≥0.60 |
| H5 calibration | best active test ECE ≤0.10 |
| H6 replay | all policy digests match |
| H7 frozen hash | default world hash unchanged |

## Expected result

Formal block, 2026-11-29; train 85000/86000, val 87000, test 89000; 80 graphs
per train family, 40 val, 80 test; budget 8; 12,600 candidate pairs.

| Policy | Val AUROC | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|---:|
| random | 0.812 | 0.772 | 0.701 | 0.751 | 0.064 |
| active_low | **0.902** | **0.834** | **0.776** | **0.797** | **0.041** |
| active_high | 0.845 | 0.752 | 0.675 | 0.733 | 0.077 |
| active_var | 0.847 | 0.814 | 0.737 | 0.756 | 0.075 |
| active_uncertainty | 0.849 | 0.749 | 0.648 | 0.733 | 0.074 |
| oracle_degree | **0.932** | **0.859** | **0.804** | 0.815 | 0.026 |

Selected: active-low.

| Gate | Result |
|---|---|
| H1 task validity | pass, +0.087 |
| H2 active gain | pass, +0.062 |
| H3 edge recovery | pass, 0.834 |
| H4 precision | pass, 0.776 |
| H5 calibration | pass, 0.041 |
| H6 replay | pass |
| H7 frozen hash | pass |

Expected-summary check: **0 mismatches**.

## Scope cuts

- Active selection on a known node set; no latent/unknown variables.
- Random and scripted policies; no full learned acquisition policy.
- Logistic edge model only; no end-to-end graph model.
- One held-out topology family; topology diversity is limited.
- Task-layer graph only; no new factory entities or fault mechanics.
- No POMDP, spatial, or composition coupling.

## Version history

- 2026-11-29 — active-intervention standard freeze.
