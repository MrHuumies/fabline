# Experiment 0110 — Adaptive intervention selection for edge recovery

- **Status:** complete (positive; frozen as standard `factory-v0.15`)
- **Date:** 2026-11-29
- **Type:** causal / active intervention selection
- **Task:** `factory.causal.active-intervention.v1`
- **Code:** `src/fabline/harness/active_intervention.py`
- **CLI:** `python -m fabline active-intervention`;
  `python -m fabline benchmark-v15`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** [`factory-v0.15`](../../../benchmarks/factory-v0.15/card.md)
- **Related:** RFC 0037, ADR 0051, experiments 0108, 0109

## Result in one paragraph

**Adaptive selection is a valid standard task.** At a budget of 8 interventions,
the random-subset policy reaches AUROC **0.772** and AP **0.701**; the selected
active-low policy (upstream-first) reaches AUROC **0.834**, AP **0.776**, and
ECE **0.041** on the held-out topology. The oracle-degree upper bound is
**0.859** / **0.804**. All seven gates pass. The active gain is **+0.062
AUROC** and **+0.075 AP** over random. The task is frozen as `factory-v0.15`.
This is active selection on a known node set, not full adaptive causal
discovery with latent variables.

## Setup

- 10 nodes; 45 candidate directed pairs; hidden DAG from the 0108 families.
- Budget 8 sequential interventions; one node per step.
- Policies: random subset, active-low, active-high, active-var,
  active-uncertainty, oracle-degree.
- Observation: all-node severity + N(0, 0.05), clipped; graph hidden.
- Pair features and edge labels as in 0109; logistic edge model per policy.
- Train families 0/1 (80 graphs each, seeds 85000/86000); validation 2 (40,
  87000); test 3 (80, 89000).
- Candidate pairs: 12,600; positive rate 0.319.

## Formal results

| Policy | Val AUROC | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|---:|
| random | 0.812 | 0.772 | 0.701 | 0.751 | 0.064 |
| active_low | **0.902** | **0.834** | **0.776** | **0.797** | **0.041** |
| active_high | 0.845 | 0.752 | 0.675 | 0.733 | 0.077 |
| active_var | 0.847 | 0.814 | 0.737 | 0.756 | 0.075 |
| active_uncertainty | 0.849 | 0.749 | 0.648 | 0.733 | 0.074 |
| oracle_degree | **0.932** | **0.859** | **0.804** | 0.815 | 0.026 |

Selected: active-low (validation AUROC).

## Gates

| Gate | Result |
|---|---|
| H1 task validity | **pass**, oracle +0.087 over random |
| H2 active gain | **pass**, +0.062 over random |
| H3 edge recovery | **pass**, 0.834 ≥ 0.75 |
| H4 precision | **pass**, AP 0.776 ≥ 0.60 |
| H5 calibration | **pass**, ECE 0.041 ≤ 0.10 |
| H6 replay | pass |
| H7 frozen hash | pass |

## Interpretation

- **Active selection helps.** Upstream-first selection beats a random subset by
  +0.062 AUROC and +0.075 AP at the same budget. It is 97% of the oracle-degree
  AUROC.
- **The mechanism is visible in the source counts.** Active-low intervenes
  mostly on upstream candidate nodes; random spreads evenly across all nodes.
- **The gain is modest.** Random is a strong baseline because 8 of 10 nodes
  already observe most of the graph. Do not overclaim.
- **Active-high and active-uncertainty are negative controls.** Both are at or
  below random on test; the useful signal is upstream-first, not generic
  uncertainty.
- **This is active selection on a known node set.** No latent variables or
  unknown nodes.

## Freeze

Frozen as `factory-v0.15`, benchmark version 0.15.0, package release 0.16.0.
The expected summary is deterministic; `benchmark-v15 --check-expected` reports
0 mismatches. H2–H5 are not lowered.

## Next

1. Do not tune 0110, the graph families, budget, noise, policies, acquisition
   model, edge model, or seeds.
2. A learned acquisition policy is a method follow-up.
3. Latent-variable discovery is a new causal task.
4. Keep the causal, POMDP, spatial, and composition tiers independent.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/active_intervention.py`
- Benchmark: [`benchmarks/factory-v0.15`](../../../benchmarks/factory-v0.15/card.md)
- Raw results: `results/factory-v0.15/` (ignored)
