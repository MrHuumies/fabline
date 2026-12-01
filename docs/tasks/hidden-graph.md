# Task card — full latent-graph feasibility

- **Task ID:** `factory.causal.hidden-graph.v1`
- **Version:** 0.1.0
- **Status:** challenge (experiment 0140); full-graph line closed with orthogonal factor analysis; no benchmark freeze
- **World:** task-layer causal graph; default factory world unchanged
- **Owner:** FABLINE
- **Date:** 2026-12-01

## Phenomenon

Hidden nodes have disjoint observed child sets **and hidden-hidden tree edges**.
The target is the hidden→observed child sets plus the hidden skeleton. Hidden
directions are not evaluated; the task is a skeleton/identity audit.

This is the full-latent-graph extension of `factory-v0.19`. It asks whether the
hidden skeleton is identifiable from observed interventions alone.

## Contract

- 10 observed nodes; hidden count 2/3/4 by split.
- Child sets of size 2–3, disjoint, no direct observed edge inside a set.
- Hidden tree: each hidden node (except the root) has one parent chosen from
  earlier hidden nodes; hidden edge weights 0.6–1.0.
- Hidden state: parent propagation + N(0,1) noise.
- 16 interventions; observed DAG propagation plus hidden loadings; noise 0.05.
- Input: oracle residualization (`raw - true severity`) and oracle hidden count.
  This is an upper-bound audit, not a deployable method.
- Metrics: hidden→observed F1; hidden-hidden skeleton F1 after child-set
  matching; exact combined graph; oracle hidden-state skeleton F1.
- Split: 80 train graphs per family, 40 val, 80 test; seeds 180000/181000,
  182000, 183000.

## Results — 0140

| Stage | Hidden→obs F1 | Hidden skeleton F1 | Exact |
|---|---:|---:|---:|
| oracle hidden states | — | **0.745** | — |
| factor analysis (oracle residual/count) | 0.622 | **0.000** | 0.000 |

Thresholds selected on validation. H1/H2/H3/H6/H7 pass; H4 (skeleton ≥0.40) and
H5 (exact ≥0.10) fail.

## Gates

| Gate | Threshold | 0140 |
|---|---|---|
| H1 data valid | 280 graphs | pass |
| H2 oracle skeleton | ≥0.70 | pass, 0.745 |
| H3 hidden→observed | ≥0.60 | pass, 0.622 |
| H4 hidden skeleton | ≥0.40 | fail, 0.000 |
| H5 exact graph | ≥0.10 | fail, 0.000 |
| H6 replay/hash | digest/hash match | pass |
| H7 reported | settings/metrics reported | pass |

## Known pitfalls

- Hidden skeleton F1 is zero; orthogonal factor analysis cannot recover the
  hidden tree from these responses.
- The task evaluates skeleton, not hidden-edge direction. Direction is not
  identifiable from observed interventions alone.
- The factor baseline uses **oracle** residualization and hidden count; a
  deployable version would be weaker.
- Factor rotation is arbitrary; child sets are recoverable, hidden skeleton is
  not.
- No frozen split, seed, or expected summary.
- Task-layer only; not canonical world state.

## Next

1. Keep the challenge; do not tune factor thresholds or rotations on test.
2. A new pre-registration would need an oblique/structural equation model with
   identifiability constraints, or hidden interventions.
3. The full-graph line is closed for the current observation contract; move to
   multi-agent policies or a larger deep-RL budget.
4. Do not freeze without a separate decision.

## Version

`factory.causal.hidden-graph.v1` / 0.1.0. Not a frozen benchmark.
