# Task card — adaptive intervention selection for edge recovery

- **Task ID:** `factory.causal.active-intervention.v1`
- **Version:** 0.1.0
- **Status:** frozen standard in `factory-v0.15` (experiment 0110); learned acquisition negative (0144); VOI near-tie (0145)
- **World:** task-layer causal graph; default factory world unchanged
- **Owner:** FABLINE
- **Date:** 2026-11-29

## Phenomenon

A hidden directed acyclic graph must be recovered from intervention responses.
Unlike the fixed-budget edge-recovery task (0109), the policy chooses which node
to intervene on next. With a budget of 8 of 10 nodes, the selection order
determines which edges are observable. The task tests whether active selection
beats a random subset at the same budget.

## Contract

- **Graph:** 10 nodes; 45 candidate directed pairs `(u, v)` with `u < v`;
  hidden DAG from the 0108 families.
- **Budget:** 8 sequential interventions; one node per step.
- **Observation per intervention:** all-node severity + N(0, 0.05), clipped to
  [0, 1]; graph hidden.
- **Policies:**
  - random subset of 8;
  - active-low: lowest observed mean response (upstream-first);
  - active-high: highest observed mean response;
  - active-var: highest response variance;
  - active-uncertainty: logistic acquisition model; choose the node covering
    the most uncertain pairs;
  - oracle-degree: true out-degree top 8 (upper bound).
- **Pair features / label:** as in 0109 (on/off mean/max/std, reverse,
  contrasts, sums); label is direct-edge presence.
- **Split:** train families 0/1; validation 2; test 3. Seed ranges are disjoint.
- **Metrics:** AUROC, AP, accuracy, balanced accuracy, macro-F1, ECE, Brier.
- **Determinism:** same config reproduces all policy digests; default world hash
  unchanged.

## Baselines

| Baseline | Rule |
|---|---|
| random | random 8-node subset |
| active_low | upstream-first sequential rule |
| active_high | downstream-first sequential rule |
| active_var | highest response variance |
| active_uncertainty | acquisition model on pair entropy |
| oracle_degree | true out-degree top 8 |

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | oracle-degree ≥ random +0.05 AUROC |
| H2 active gain | best active ≥ random +0.03 AUROC |
| H3 edge recovery | best active AUROC ≥0.75 |
| H4 precision | best active AP ≥0.60 |
| H5 calibration | best active ECE ≤0.10 |
| H6 replay | all policy digests match |
| H7 frozen hash | default world hash unchanged |

## Learned acquisition (0144)

A response-based node scorer predicts true node degree from the current
intervention responses and chooses the highest predicted candidate. It never
sees the graph at execution.

| Policy | Test AUROC | Test AP | ECE |
|---|---:|---:|---:|
| oracle-degree | **0.859** | **0.804** | 0.026 |
| active-low | **0.834** | **0.776** | 0.041 |
| **learned** | **0.800** | **0.736** | **0.053** |
| random | 0.772 | 0.701 | 0.064 |

The learned gain over random is +0.028, below the +0.03 gate, and it trails
active-low by 0.034 AUROC. H2/H3 fail; H1/H4/H5/H6/H7/H8 pass. The
learned-acquisition line is closed at this representation. See
[`experiments/0144-active-learned`](../experiments/0144-active-learned/summary.md).

## Value-of-information acquisition (0145)

Each candidate is labeled by the edge-recovery AUROC after adding it and
completing the budget with active-low; a regressor ranks candidates from the
current response state.

| Policy | Test AUROC | Test AP | ECE |
|---|---:|---:|---:|
| oracle-degree | **0.8595** | **0.8040** | 0.026 |
| active-low | **0.8336** | **0.7757** | 0.041 |
| **VOI** | **0.8331** | **0.7686** | **0.048** |
| random | 0.7718 | 0.7006 | 0.064 |

VOI passes the random-gain gate (+0.061) but fails H3 by 0.0005 AUROC. It
recovers the active-low heuristic but does not beat it. H2/H4/H5/H6/H7/H8 pass;
H3 fails. The VOI line is closed at this representation. See
[`experiments/0145-active-voi`](../experiments/0145-active-voi/summary.md).

## Known pitfalls

- Active selection on a known node set; no latent variables or unknown nodes.
- The random subset is a strong baseline; the expected gain is modest.
- The acquisition model is a simple logistic uncertainty baseline, not a full
  learned intervention policy.
- The learned acquisition policy is a degree proxy, not a value-of-information
  policy; it does not beat active-low (0144).
- The VOI policy recovers active-low but does not beat it (0145); a different
  objective or graph family is a new pre-registration.
- The graph families, budget, and noise are design choices, not tuned per
  policy.
- The task layer is not canonical world state.
- The default world hash gate is a non-interference check.

## Version

`factory.causal.active-intervention.v1` / 0.1.0; frozen in `factory-v0.15`.

## Changelog

- 2026-11-29 — frozen as standard in `factory-v0.15`.
- 2026-12-02 — learned acquisition negative (0144); active-low unchanged.
- 2026-12-02 — value-of-information near-tie (0145); active-low unchanged.
