# Experiment 0109 — Edge recovery from intervention responses

- **Status:** complete (positive; frozen as standard `factory-v0.14`)
- **Date:** 2026-11-29
- **Type:** causal / edge recovery
- **Task:** `factory.causal.edge-recovery.v1`
- **Code:** `src/fabline/harness/edge_recovery.py`
- **CLI:** `python -m fabline edge-recovery`;
  `python -m fabline benchmark-v14`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** [`factory-v0.14`](../../../benchmarks/factory-v0.14/card.md)
- **Related:** RFC 0036, ADR 0050, experiments 0079, 0108

## Result in one paragraph

**Edge recovery is a valid standard task.** On the held-out random DAG, the
scripted intervention contrast recovers edges at AUROC **0.874** and AP
**0.784**; the selected learned model (logistic) reaches AUROC **0.914**, AP
**0.835**, accuracy **0.828**, and ECE **0.035**. The prior is AUROC 0.500 /
AP 0.344. All six gates pass. The task is frozen as `factory-v0.14`. This is
direct-edge recovery on a known node set with sampled interventions, not full
causal discovery with latent variables.

## Setup

- 10 nodes; 45 candidate directed pairs `(u, v)` with `u < v`.
- Hidden DAG from the 0108 families: layered 3-3-4, chain with skips, two-hub
  branch, random DAG (held out).
- 16 interventions per graph: every node once plus six random repeats.
- Source severity 1.0; child severity = max(parent × transmittance);
  transmittance 0.65–0.98.
- Observation: all-node severity + N(0, 0.05), clipped; graph hidden.
- Train families 0/1 (80 graphs each, seeds 75000/76000); validation 2 (40,
  77000); test 3 (80, 79000).
- Candidate pairs: 12,600; positive rate 0.320.
- Baselines: prior, correlation, logistic, GBDT, MLP. Selection uses validation
  AUROC; gates use the selected model on test.

## Formal results

| Model | Val AUROC | Test AUROC | Test AP | Accuracy | ECE |
|---|---:|---:|---:|---:|---:|
| prior | — | 0.500 | 0.344 | 0.656 | 0.025 |
| correlation | — | 0.874 | 0.784 | 0.756 | 0.075 |
| logistic | **0.936** | **0.914** | **0.835** | **0.828** | **0.035** |
| gbdt | 0.932 | 0.910 | 0.822 | 0.813 | 0.085 |
| mlp | 0.936 | 0.915 | 0.833 | 0.825 | 0.036 |

Selected: logistic (validation AUROC). The MLP is marginally higher on test
AUROC/AP but lower on validation selection order; both are reported.

## Gates

| Gate | Result |
|---|---|
| H1 task validity | **pass**, correlation AUROC 0.874 |
| H2 learned recovery | **pass**, 0.914 ≥ 0.75 |
| H3 precision | **pass**, AP 0.835 ≥ 0.60 |
| H4 calibration | **pass**, ECE 0.035 ≤ 0.10 |
| H5 replay | pass |
| H6 frozen hash | pass |

## Interpretation

- **Intervention contrasts are a strong signal.** The scripted correlation
  baseline reaches AUROC 0.874 / AP 0.784; the task is not a random-label
  problem.
- **Learned models improve over correlation.** The logistic model gains +0.040
  AUROC and +0.051 AP; GBDT and MLP are close.
- **The gain is modest, not a new mechanism.** Direct edges are strongly
  reflected in pairwise intervention responses; the task is a clean causal
  diagnostic, but the correlation baseline is already strong.
- **This is direct-edge recovery on a known node set.** The interventions are
  sampled, not adaptive; latent variables and unknown node sets are out of
  scope.
- **The pilot held.** Pilot logistic AUROC was 0.910 / AP 0.829; formal is
  0.914 / 0.835. The pilot was not optimistic.

## Freeze

Frozen as `factory-v0.14`, benchmark version 0.14.0, package release 0.15.0.
The expected summary is deterministic; `benchmark-v14 --check-expected` reports
0 mismatches. H2–H4 are not lowered.

## Next

1. Do not tune 0109, the topology families, intervention budget, noise,
   features, classifiers, or seeds.
2. Adaptive intervention selection is a new pre-registration.
3. Latent variables and unknown node sets are a new task.
4. The next project step is the full document cleanup requested by the owner.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/edge_recovery.py`
- Benchmark: [`benchmarks/factory-v0.14`](../../../benchmarks/factory-v0.14/card.md)
- Raw results: `results/factory-v0.14/` (ignored)
