# factory-v0.19 benchmark specification

- **Status:** frozen; causal-hidden-node tier; **standard**
- **Version:** 0.19.0
- **Package release:** pending (0.20.0)
- **Date:** 2026-12-01
- **World:** task-layer causal graph; default factory world unchanged
- **Plan:** `hidden-node-v0.19`
- **Runner:** `python -m fabline benchmark-v19`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.18` and earlier benchmarks remain immutable

## Purpose

`factory-v0.19` tests **hidden-node identity recovery** with an unknown hidden
count. Ten observed nodes are influenced by disjoint hidden confounders: train
has two hidden nodes, validation three, test four. The task is to recover the
hidden partition, the hidden count, and the hidden-to-observed edges.

This extends `factory-v0.18` from a fixed two-group cluster to unknown-count
identity recovery. Overlapping child sets and hidden-hidden edges are out of
scope.

## Contract

- **Graph:** 10 observed nodes; 45 candidate pairs; observed DAG from the 0108
  families.
- **Hidden structure:** disjoint child sets, no direct observed edge inside a
  group; loadings 0.6–1.0; hidden state N(0,1).
- **Hidden counts:** train 2 (child sizes 2–4); validation 3 (sizes 2–3);
  test 4 (four child pairs).
- **Interventions:** 16 per graph; every node once plus repeats.
- **Observation:** observed-node severity + hidden offsets + N(0,0.05), clipped
  to [0,1]; graph and hidden nodes hidden.
- **Decoder:** spectral count estimate (k = 2–4 by silhouette), then the
  pair-score threshold whose component count is closest to k, breaking ties by
  within-group pair-score cohesion.
- **Metrics:** ARI, hidden-count accuracy, hidden→observed edge F1 under best
  matching, exact identity recovery, pair AUROC/AP/ECE.
- **Split:** train families 0/1 (80 graphs each, seeds 130000/131000);
  validation family 2 (40, 132000); test family 3 (80, 133000).
- **Model selection:** validation hidden-count accuracy, then exact identity,
  then ARI.
- **Determinism:** same config reproduces the data digest; default world hash
  unchanged.

## Baselines

| Baseline | Rule |
|---|---|
| correlation | abs Pearson correlation + hybrid decoder |
| combined logistic / GBDT / MLP | pair features + correlation + hybrid decoder |
| threshold decoder | 0134 fixed threshold decoder; count-awareness ablation |
| oracle-k | true hidden count + hybrid decoder; decoder upper bound |

## Gates

| Gate | Threshold |
|---|---|
| H1 hidden count | selected hybrid count accuracy ≥0.50 |
| H2 identity recovery | selected hybrid ARI ≥0.80 |
| H3 edge F1 | selected hybrid edge F1 ≥0.75 |
| H4 exact identity | selected hybrid exact identity ≥0.40 |
| H5 count gain | hybrid count > threshold count |
| H6 exact gain | hybrid exact > threshold exact |
| H7 combined gain | selected hybrid ARI ≥ correlation hybrid ARI +0.03 |
| H8 oracle-k retention | hybrid count ≥0.90 × oracle-k count |
| H9 replay/hash | digest and frozen world hash match |

## Expected result

Formal block, 2026-12-01; 80 graphs per train family, 40 validation, 80 test;
16 interventions; 12,600 candidate pairs; positive rate 0.1288.

| Model | Hybrid ARI | Count | Edge F1 | Exact | Threshold count | Threshold exact |
|---|---:|---:|---:|---:|---:|---:|
| correlation | 0.816 | 0.562 | 0.840 | 0.350 | 0.325 | 0.213 |
| combined logistic | 0.858 | 0.637 | 0.871 | 0.500 | 0.350 | 0.313 |
| combined GBDT | 0.826 | 0.500 | 0.822 | 0.412 | 0.313 | 0.263 |
| combined MLP | **0.872** | **0.613** | **0.871** | **0.550** | 0.287 | 0.263 |
| oracle-k MLP | 0.874 | 0.625 | 0.874 | 0.562 | — | — |

Selected: combined MLP.

| Gate | Result |
|---|---|
| H1 hidden count | pass, 0.613 |
| H2 identity recovery | pass, 0.872 |
| H3 edge F1 | pass, 0.871 |
| H4 exact identity | pass, 0.550 |
| H5 count gain | pass, 0.613 > 0.287 |
| H6 exact gain | pass, 0.550 > 0.263 |
| H7 combined gain | pass, +0.056 |
| H8 oracle-k retention | pass |
| H9 replay/hash | pass |

Expected-summary check: **0 mismatches**.

## Scope cuts

- The standard is decoder-specific; the 0134 threshold decoder is a challenge.
- Disjoint child sets only; overlapping children and hidden-hidden edges are
  separate.
- Known observed node set; hidden count is 2/3/4 by split.
- Hand-crafted pair features and standard classifiers, not an end-to-end GNN.
- One held-out topology family.
- Task layer is not canonical world state.

## Version history

- 2026-12-01 — hidden-node identity standard freeze under the count-aware
  decoder.
