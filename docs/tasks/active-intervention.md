# Task card — adaptive intervention selection for edge recovery

- **Task ID:** `factory.causal.active-intervention.v1`
- **Version:** 0.1.0
- **Status:** frozen standard in `factory-v0.15` (experiment 0110)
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

## Known pitfalls

- Active selection on a known node set; no latent variables or unknown nodes.
- The random subset is a strong baseline; the expected gain is modest.
- The acquisition model is a simple logistic uncertainty baseline, not a full
  learned intervention policy.
- The graph families, budget, and noise are design choices, not tuned per
  policy.
- The task layer is not canonical world state.
- The default world hash gate is a non-interference check.

## Version

`factory.causal.active-intervention.v1` / 0.1.0; frozen in `factory-v0.15`.
