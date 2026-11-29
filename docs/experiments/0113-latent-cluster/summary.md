# Experiment 0113 — Latent-cluster recovery

- **Status:** complete (positive; frozen as standard `factory-v0.18`)
- **Date:** 2026-11-30
- **Type:** causal / latent structure
- **Task:** `factory.causal.latent-cluster.v1`
- **Code:** `src/fabline/harness/latent_cluster.py`
- **CLI:** `python -m fabline latent-cluster`;
  `python -m fabline benchmark-v18`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** [`factory-v0.18`](../../../benchmarks/factory-v0.18/card.md)
- **Related:** RFC 0040, ADR 0054, experiments 0111, 0112

## Result in one paragraph

**Latent-cluster recovery is a valid standard task.** With 16 interventions,
correlation plus top-6 clustering recovers the latent groups at ARI **0.764**,
exact **0.725**, pair AP **0.894**. The selected combined MLP reaches ARI
**0.852**, exact **0.8125**, pair AP **0.948**, and ECE **0.005**. All eight
gates pass. The task is frozen as `factory-v0.18`. This is cluster-level
latent-structure recovery, not hidden-node identity recovery.

## Setup

- 10 observed nodes; 45 candidate pairs; hidden observed DAG from the 0108
  families.
- Two disjoint latent groups of three observed children each; state N(0, 1)
  per intervention; loadings 0.6–1.0.
- 16 interventions per graph; observed response = propagation + confounder
  offsets + N(0, 0.05), clipped.
- Label: same latent group.
- Decoding: top-6 pair scores → union-find components.
- Features: standard 0109 pair features; combined models add abs correlation.
- Train families 0/1 (80 graphs each, seeds 120000/121000); validation 2 (40,
  122000); test 3 (80, 123000).
- Candidate pairs: 12,600; positive rate 0.133.

## Formal results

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

## Gates

| Gate | Result |
|---|---|
| H1 task validity | **pass**, correlation ARI 0.764 |
| H2 combined gain | **pass**, +0.088 ARI |
| H3 cluster recovery | **pass**, 0.852 ≥ 0.70 |
| H4 exact groups | **pass**, 0.8125 ≥ 0.55 |
| H5 pair precision | **pass**, AP 0.948 ≥ 0.80 |
| H6 calibration | **pass**, ECE 0.005 ≤ 0.10 |
| H7 replay | pass |
| H8 frozen hash | pass |

## Interpretation

- **Correlation finds the groups but attaches stray nodes.** It reaches
  0.764 ARI / 0.725 exact, but its pair ECE is 0.142 and its clustering is less
  precise.
- **Intervention features alone are weak for clustering.** They reach only
  0.25–0.29 ARI; the pair features do not carry the latent grouping.
- **The combination is the mechanism.** Combined MLP reaches 0.852 ARI / 0.8125
  exact and 0.948 pair AP, with ECE 0.005.
- **This is cluster-level latent-structure recovery.** Hidden-node identities
  and full latent-graph recovery are out of scope.
- **The pilot held.** Pilot combined MLP 0.839 ARI / 0.825 exact; formal 0.852 /
  0.8125.

## Freeze

Frozen as `factory-v0.18`, benchmark version 0.18.0, package release 0.19.0.
The expected summary is deterministic; `benchmark-v18 --check-expected` reports
0 mismatches. H2–H6 are not lowered.

## Next

1. Do not tune 0113, the graph families, groups, budget, noise, features,
   classifiers, decoder, or seeds.
2. Hidden-node identity recovery is a new task.
3. A learned cluster decoder is a method follow-up.
4. Keep the causal, POMDP, spatial, and composition tiers independent.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/latent_cluster.py`
- Benchmark: [`benchmarks/factory-v0.18`](../../../benchmarks/factory-v0.18/card.md)
- Raw results: `results/factory-v0.18/` (ignored)
