# Experiment 0111 — Latent-confounder robustness for edge recovery

- **Status:** complete (positive; frozen as standard `factory-v0.16`)
- **Date:** 2026-11-29
- **Type:** causal / latent confounding
- **Task:** `factory.causal.latent-confounder.v1`
- **Code:** `src/fabline/harness/latent_confounder.py`
- **CLI:** `python -m fabline latent-confounder`;
  `python -m fabline benchmark-v16`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** [`factory-v0.16`](../../../benchmarks/factory-v0.16/card.md)
- **Related:** RFC 0038, ADR 0052, experiments 0109, 0110

## Result in one paragraph

**Latent-confounder robustness is a valid standard task.** Raw correlation is
fooled by the hidden confounders: confounded non-edges score **0.62** vs
**0.20** for ordinary non-edges (signal **0.416**), and correlation edge
recovery is at chance (AUROC **0.510**, AP **0.324**). The selected intervention
model (GBDT) reaches AUROC **0.800**, AP **0.681**, and ECE **0.091** on the
held-out topology. All six gates pass. The task is frozen as `factory-v0.16`.
This is confounder-robust edge recovery, not latent-structure recovery.

## Setup

- 10 observed nodes; 45 candidate pairs; hidden observed DAG from the 0108
  families.
- Two latent confounders, three observed children each; state N(0, 1) per
  intervention; loadings 0.6–1.0.
- 24 interventions per graph; observed response = propagation + confounder
  offsets + N(0, 0.05), clipped.
- Label: observed direct edge only; confounded pairs are negative unless a
  direct observed edge also exists.
- Features: standard 0109 intervention pair features.
- Train families 0/1 (80 graphs each, seeds 105000/106000); validation 2 (40,
  107000); test 3 (80, 109000).
- Candidate pairs: 12,600; positive rate 0.314.

## Formal results

| Model | Val AUROC | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|---:|
| prior | — | 0.500 | 0.335 | 0.665 | 0.021 |
| correlation | — | 0.510 | 0.324 | 0.594 | 0.184 |
| logistic | 0.821 | 0.780 | 0.632 | 0.728 | 0.050 |
| gbdt | **0.837** | **0.800** | **0.681** | **0.749** | **0.091** |
| mlp | 0.835 | 0.801 | 0.672 | 0.739 | 0.058 |

Selected: GBDT (validation AUROC).

## Gates

| Gate | Result |
|---|---|
| H1 confounder signal | **pass**, 0.416 |
| H2 latent-robust recovery | **pass**, 0.800 ≥ 0.75 |
| H3 precision | **pass**, AP 0.681 ≥ 0.60 |
| H4 calibration | **pass**, ECE 0.091 ≤ 0.10 |
| H5 replay | pass |
| H6 frozen hash | pass |

## Interpretation

- **Correlation is not causation here.** The confounded pairs have a strong
  response correlation but no direct observed edge; correlation edge recovery
  is at chance.
- **Intervention features are robust.** The intervention models recover the
  observed edges while ignoring the confounded pairs; GBDT and MLP are close.
- **The GBDT calibration is close to the gate.** ECE 0.091 is under 0.10 but
  not comfortable. The MLP is better calibrated (0.058) but selected second on
  validation AUROC; both are reported.
- **This is confounder-robust edge recovery.** The hidden confounders are not
  recovered as nodes or edges; that is a different task.
- **The pilot held.** Pilot selected MLP 0.793/0.668; formal selected GBDT
  0.800/0.681.

## Freeze

Frozen as `factory-v0.16`, benchmark version 0.16.0, package release 0.17.0.
The expected summary is deterministic; `benchmark-v16 --check-expected` reports
0 mismatches. H2–H4 are not lowered.

## Next

1. Do not tune 0111, the graph families, confounders, loadings, budget, noise,
   features, classifiers, or seeds.
2. Latent-structure recovery is a new task.
3. A learned confounder detector is a method follow-up.
4. Keep the causal, POMDP, spatial, and composition tiers independent.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/latent_confounder.py`
- Benchmark: [`benchmarks/factory-v0.16`](../../../benchmarks/factory-v0.16/card.md)
- Raw results: `results/factory-v0.16/` (ignored)
