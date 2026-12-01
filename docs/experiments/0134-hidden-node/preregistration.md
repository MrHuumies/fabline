# Experiment 0134 — Hidden-node identity recovery

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** causal / latent-structure recovery
- **Task:** `factory.causal.hidden-node.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_node.py`
- **CLI:** `python -m fabline hidden-node`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0057, experiments 0111–0113, 0129

## Question

Can a model recover **hidden-node identities** — the number of hidden
confounders, their observed child sets, and the hidden-to-observed edges — when
the hidden count is unknown and changes across splits? Train has two hidden
nodes, validation three, test four.

This extends latent-cluster recovery from a fixed two-group partition to
unknown-count identity recovery. Overlapping child sets and hidden-hidden edges
are out of scope.

## Data

- 10 observed nodes; 45 candidate pairs; observed DAG from the 0108 families.
- Hidden groups are disjoint child sets with no direct observed edge inside a
  group.
- Family 0: 2 hidden nodes, child sizes 2–3.
- Family 1: 2 hidden nodes, child sizes 3–4.
- Family 2 (validation): 3 hidden nodes, child sizes 2–3.
- Family 3 (test): 4 hidden nodes, child sizes 2.
- 16 interventions per graph; every observed node once plus repeats.
- Loadings 0.6–1.0, hidden state N(0, 1), noise N(0, 0.05), clipped [0, 1].
- 80 train graphs per family, 40 validation, 80 test; disjoint seed ranges.

## Method

- Pair features from `_pair_features`, optionally plus absolute correlation.
- Baselines: prior, correlation, intervention logistic/GBDT/MLP, combined
  logistic/GBDT/MLP.
- Decoder: threshold the 45 pair scores and take connected components of size
  ≥2. The threshold is selected on validation ARI.
- Metrics:
  - pair AUROC/AP/ECE;
  - adjusted Rand index (ARI);
  - hidden-count accuracy;
  - hidden→observed edge F1 under best group matching;
  - exact identity recovery (all hidden groups match exactly).

## Pilot and formal-size run

Small pilot (20/10/20) was a challenge: combined ARI 0.747, count 0.25, exact
0.20; H2/H4/H6 failed.

Full-size design check (80/40/80, the formal run) selected combined GBDT:

| Metric | Correlation | Selected combined |
|---|---:|---:|
| ARI | 0.741 | **0.756** |
| Hidden-count accuracy | 0.325 | 0.313 |
| Edge F1 | 0.753 | 0.738 |
| Exact identity | 0.213 | **0.263** |
| Pair AP | 0.884 | 0.890 |

The full-size run is a **challenge**, not a standard: H2 (combined gain) and H4
(hidden count) fail. Gates are not lowered.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | correlation ARI ≥0.50 |
| H2 combined gain | selected ARI ≥ correlation +0.03 |
| H3 identity recovery | selected ARI ≥0.70 |
| H4 hidden count | selected count accuracy ≥0.40 |
| H5 edge F1 | selected edge F1 ≥0.60 |
| H6 exact identity | selected exact identity ≥0.25 |
| H7 pair precision | selected pair AP ≥0.80 |
| H8 replay | data digest matches |
| H9 frozen hash | default world hash unchanged |

## Freeze rule

- All gates pass: report a standard task; no automatic freeze.
- H1 passes and any of H2–H7 fail: report a **challenge**. Do not lower gates or
  tune the decoder/threshold on test.
- H1 fails: the task is not valid; report and stop.
- H8/H9 fail: determinism/contract issue; fix it.

## Analysis

- Report ARI, hidden-count accuracy, edge F1, exact identity, and pair AP.
- Compare correlation vs combined; the combined gain is the question.
- Report hidden-count and exact-identity failures directly.
- Positive/negative results go first.
- This is a task-layer causal result, not world physics.

## Do not

- Lower gates after the formal run.
- Tune the decoder, threshold grid, loadings, noise, or group sizes on test.
- Freeze a benchmark without a separate decision.
- Claim full latent-graph recovery; overlapping children and hidden-hidden edges
  are out of scope.
- Retune 0111–0113 or 0129.
