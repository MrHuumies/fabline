# factory-v0.18 benchmark specification

- **Status:** frozen; causal-latent-cluster tier; **standard**
- **Version:** 0.18.0
- **Package release:** 0.19.0
- **Date:** 2026-11-30
- **World:** task-layer causal graph; default factory world unchanged
- **Plan:** `latent-cluster-v0.18`
- **Runner:** `python -m fabline benchmark-v18`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.17` and earlier benchmarks remain immutable

## Purpose

`factory-v0.18` tests **latent-cluster recovery**. Two disjoint hidden
confounders each influence three observed nodes. The target is the two latent
groups: identify the six confounded nodes and partition them into two groups of
three. Pair-level same-cluster scores are decoded with top-6 clustering.

This is cluster-level latent-structure recovery. Hidden node identities and a
full latent graph are out of scope.

## Contract

- **Graph:** 10 observed nodes; 45 candidate pairs; hidden observed DAG from
  the 0108 families.
- **Latent structure:** two disjoint hidden confounders, three observed
  children each, loadings 0.6–1.0, state N(0, 1) per intervention.
- **Interventions:** 16 per graph; every node once plus repeats.
- **Observation:** observed-node severity + confounder offsets + N(0, 0.05),
  clipped to [0, 1]; graph and confounders hidden.
- **Label:** 1 if the pair is in the same latent group.
- **Decoding:** top-6 pair scores → union-find components.
- **Metrics:** ARI, exact two-group recovery (ignoring singleton attachments),
  pair AUROC/AP/ECE.
- **Split:** train families 0/1; validation 2; test 3. Seed ranges are disjoint.
- **Determinism:** same config reproduces the data digest; default world hash
  unchanged.

## Baselines

| Baseline | Rule |
|---|---|
| prior | train positive rate |
| correlation | abs Pearson correlation + top-6 clustering |
| intervention-only | logistic / GBDT / MLP on pair features |
| combined | pair features + correlation |

Model selection uses validation ARI among combined models.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | correlation ARI ≥0.50 |
| H2 combined gain | selected ARI ≥ correlation +0.03 |
| H3 cluster recovery | selected ARI ≥0.70 |
| H4 exact groups | selected exact ≥0.55 |
| H5 pair precision | selected pair AP ≥0.80 |
| H6 calibration | selected pair ECE ≤0.10 |
| H7 replay | data digest matches |
| H8 frozen hash | default world hash unchanged |

## Expected result

Formal block, 2026-11-30; train 120000/121000, val 122000, test 123000; 80
graphs per train family, 40 val, 80 test; 16 interventions; 12,600 candidate
pairs; positive rate 0.133.

| Model | Val ARI | Test ARI | Exact | Pair AUROC | Pair AP | Pair ECE |
|---|---:|---:|---:|---:|---:|---:|
| prior | — | 0.000 | 0.000 | 0.500 | 0.133 | 0.000 |
| correlation | — | 0.764 | 0.725 | 0.978 | 0.894 | 0.142 |
| intervention_logistic | 0.264 | 0.258 | 0.013 | 0.678 | 0.240 | 0.014 |
| intervention_gbdt | 0.227 | 0.250 | 0.000 | 0.775 | 0.286 | 0.046 |
| intervention_mlp | 0.264 | 0.287 | 0.013 | 0.708 | 0.262 | 0.016 |
| combined_logistic | 0.676 | 0.834 | 0.800 | 0.987 | 0.940 | 0.019 |
| combined_gbdt | 0.736 | 0.830 | 0.762 | 0.990 | 0.952 | 0.015 |
| combined_mlp | **0.744** | **0.852** | **0.8125** | **0.989** | **0.948** | **0.005** |

Selected: combined MLP.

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

Expected-summary check: **0 mismatches**.

## Scope cuts

- Cluster-level latent-structure recovery, not hidden node identities or a full
  latent graph.
- Known observed node set; no unknown nodes.
- Fixed 16-intervention sample; adaptive selection is 0110.
- Hand-crafted pair features and standard classifiers, not an end-to-end GNN.
- One held-out topology family; topology diversity is limited.
- No POMDP, spatial, or composition coupling.

## Version history

- 2026-11-30 — latent-cluster standard freeze.
