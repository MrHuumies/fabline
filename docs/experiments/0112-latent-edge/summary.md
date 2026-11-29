# Experiment 0112 — Latent-edge recovery

- **Status:** complete (positive; frozen as standard `factory-v0.17`)
- **Date:** 2026-11-29
- **Type:** causal / latent structure
- **Task:** `factory.causal.latent-edge.v1`
- **Code:** `src/fabline/harness/latent_edge.py`
- **CLI:** `python -m fabline latent-edge`;
  `python -m fabline benchmark-v17`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** [`factory-v0.17`](../../../benchmarks/factory-v0.17/card.md)
- **Related:** RFC 0039, ADR 0053, experiments 0109, 0110, 0111

## Result in one paragraph

**Latent-edge recovery is a valid standard task.** Correlation detects latent
pairs but is imprecise: AUROC **0.918**, AP **0.680**. Intervention-only GBDT is
**0.875 / 0.431**. The combined GBDT (pair features + correlation) reaches
**AUROC 0.975**, **AP 0.911**, accuracy **0.963**, and ECE **0.018**. All seven
gates pass. The task is frozen as `factory-v0.17`. This is pair-level latent-edge
recovery, not full latent-graph recovery.

## Setup

- 10 observed nodes; 45 candidate pairs; hidden observed DAG from the 0108
  families.
- Two latent confounders, three observed children each; state N(0, 1) per
  intervention; loadings 0.6–1.0.
- 24 interventions per graph; observed response = propagation + confounder
  offsets + N(0, 0.05), clipped.
- Label: 1 if the pair shares a hidden confounder.
- Features: standard 0109 pair features; combined models add abs correlation.
- Train families 0/1 (80 graphs each, seeds 110000/111000); validation 2 (40,
  112000); test 3 (80, 113000).
- Candidate pairs: 12,600; positive rate 0.125.

## Formal results

| Model | Val AUROC | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|---:|
| prior | — | 0.500 | 0.124 | 0.876 | 0.003 |
| correlation | — | 0.918 | 0.680 | 0.893 | 0.113 |
| intervention_logistic | 0.771 | 0.756 | 0.340 | 0.880 | 0.018 |
| intervention_gbdt | 0.873 | 0.875 | 0.431 | 0.876 | 0.038 |
| intervention_mlp | 0.811 | 0.822 | 0.440 | 0.888 | 0.010 |
| combined_logistic | 0.934 | 0.956 | 0.845 | 0.946 | 0.011 |
| combined_gbdt | **0.963** | **0.975** | **0.911** | **0.963** | **0.018** |
| combined_mlp | 0.944 | 0.967 | 0.895 | 0.959 | 0.007 |

Selected: combined GBDT.

## Gates

| Gate | Result |
|---|---|
| H1 task validity | **pass**, correlation 0.918 |
| H2 combined gain | **pass**, +0.057 AUROC over correlation |
| H3 latent recovery | **pass**, 0.975 ≥ 0.90 |
| H4 precision | **pass**, AP 0.911 ≥ 0.75 |
| H5 calibration | **pass**, ECE 0.018 ≤ 0.10 |
| H6 replay | pass |
| H7 frozen hash | pass |

## Interpretation

- **Correlation finds latent pairs but is imprecise.** It reaches 0.918 AUROC
  but only 0.680 AP; direct edges also correlate.
- **Intervention features alone are not enough.** GBDT is 0.875 AUROC but only
  0.431 AP; the pair features do not carry the latent correlation.
- **The combination is the mechanism.** Adding correlation to intervention
  features raises AP from 0.431 to 0.911 and AUROC from 0.875 to 0.975.
- **This is pair-level latent-edge recovery.** Hidden node identities and full
  latent-graph recovery are out of scope.
- **The pilot held.** Pilot combined GBDT 0.968/0.903; formal 0.975/0.911.

## Freeze

Frozen as `factory-v0.17`, benchmark version 0.17.0, package release 0.18.0.
The expected summary is deterministic; `benchmark-v17 --check-expected` reports
0 mismatches. H2–H5 are not lowered.

## Next

1. Do not tune 0112, the graph families, confounders, loadings, budget, noise,
   features, classifiers, or seeds.
2. Full latent-graph recovery is a new task.
3. A learned confounder detector is a method follow-up.
4. Keep the causal, POMDP, spatial, and composition tiers independent.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/latent_edge.py`
- Benchmark: [`benchmarks/factory-v0.17`](../../../benchmarks/factory-v0.17/card.md)
- Raw results: `results/factory-v0.17/` (ignored)
