# Experiment 0108 — Root-cause diagnosis on a fault-propagation graph

- **Status:** complete (positive; frozen as standard `factory-v0.13`)
- **Date:** 2026-11-29
- **Type:** causal / root-cause diagnosis
- **Task:** `factory.fault.root-cause.v1`
- **Code:** `src/fabline/harness/root_cause.py`
- **CLI:** `python -m fabline root-cause`;
  `python -m fabline benchmark-v13`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** [`factory-v0.13`](../../../benchmarks/factory-v0.13/card.md)
- **Related:** RFC 0035, ADR 0049, experiments 0079, 0100

## Result in one paragraph

**Root-cause diagnosis is a valid standard task.** The graph-feature MLP reaches
**0.6625 top-1** on the held-out random DAG, versus **0.294** for the best flat
model, **0.156** for the train prior, and **0.319** for the scripted downstream
heuristic. Top-3 is **0.981**, MRR **0.817**, and ECE **0.025**. All six gates
pass. The pilot was optimistic (0.781 top-1 on different seeds); the formal
block is the result. The task is frozen as `factory-v0.13`. This is root-cause
diagnosis on a known graph, not full edge recovery.

## Setup

- 10 nodes: 6 candidate roots, 4 leaf sensors; directed acyclic graph.
- Families: 0 layered 3-3-4; 1 chain with skip edges; 2 two-hub branch; 3 random
  DAG (held out).
- Root severity 1.0; child severity = max(parent × transmittance);
  transmittance 0.65–0.98; sensor noise 0.05.
- Every candidate has a path to at least one sensor.
- Train families 0/1 (160 episodes each, seeds 95000/96000); validation family 2
  (80, 97000); test family 3 (160, 99000).
- Candidate rows: 3,360; positive rate 1/6.
- Baselines: prior, scripted downstream, flat GBDT/MLP, graph GBDT/MLP. Model
  selection uses validation top-1; gates use the selected model on test.

## Formal results

| Model | Val top-1 | Test top-1 | Test top-3 | Test MRR | Test ECE |
|---|---:|---:|---:|---:|---:|
| prior | — | 0.156 | 0.500 | 0.402 | — |
| downstream | — | 0.319 | 0.775 | 0.571 | — |
| flat_gbdt | 0.237 | 0.294 | 0.719 | 0.547 | 0.079 |
| flat_mlp | 0.225 | 0.275 | 0.700 | 0.521 | 0.033 |
| graph_gbdt | 0.662 | 0.619 | 0.956 | 0.778 | 0.094 |
| graph_mlp | **0.725** | **0.6625** | **0.981** | **0.817** | **0.025** |

Selected: graph MLP, flat GBDT.

## Gates

| Gate | Result |
|---|---|
| H1 task validity | **pass**, downstream +0.163 over prior |
| H2 graph gain | **pass**, graph +0.369 over flat |
| H3 root-cause | **pass**, 0.6625 ≥ 0.60 |
| H4 calibration | **pass**, ECE 0.025 ≤ 0.10 |
| H5 replay | pass |
| H6 frozen hash | pass |

## Interpretation

- **Graph structure is the active ingredient.** The same classifier class moves
  from 0.294 (flat) to 0.6625 (graph features) on the held-out topology. The
  scripted downstream heuristic is 0.319; it is much weaker than the learned
  graph model.
- **The pilot was optimistic.** The pilot graph MLP was 0.781; the formal block
  is 0.6625. Report the formal number, not the pilot.
- **This is root attribution, not edge recovery.** The graph and causal
  direction are observed. Recovering the edge set from interventions is a
  separate pre-registration.
- **Graph features are hand-crafted.** An end-to-end MPNN on the same split is a
  method follow-up, not a claim in this experiment.
- **The task is standard by the registered gates.** The test family is one
  held-out random DAG; topology diversity is still limited.

## Freeze

Frozen as `factory-v0.13`, benchmark version 0.13.0, package release 0.14.0.
The expected summary is deterministic; `benchmark-v13 --check-expected` reports
0 mismatches. H3/H4 are not lowered.

## Next

1. Do not tune 0108, the topology families, noise, transmittance, features, or
   classifiers.
2. Edge recovery from interventions is a new pre-registration.
3. An end-to-end MPNN on the same split is a method follow-up.
4. Keep the causal, POMDP, spatial, and composition tiers independent.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/root_cause.py`
- Benchmark: [`benchmarks/factory-v0.13`](../../../benchmarks/factory-v0.13/card.md)
- Raw results: `results/factory-v0.13/` (ignored)
