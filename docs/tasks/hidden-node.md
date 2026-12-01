# Task card — hidden-node identity recovery

- **Task ID:** `factory.causal.hidden-node.v1`
- **Version:** 0.1.0
- **Status:** challenge (experiment 0134); no benchmark freeze
- **World:** task-layer causal graph; default factory world unchanged
- **Owner:** FABLINE
- **Date:** 2026-12-01

## Phenomenon

Multiple hidden confounders influence disjoint sets of observed nodes. The
number of hidden nodes is unknown and changes across splits: train has two,
validation three, test four. The task is to recover the hidden-node partition,
the hidden count, and the hidden-to-observed edges from interventional
responses.

This extends latent-cluster recovery from a fixed two-group partition to
unknown-count identity recovery. Overlapping child sets and hidden-hidden edges
are out of scope.

## Contract

- **Graph:** 10 observed nodes; 45 candidate pairs; observed DAG from the 0108
  families.
- **Hidden structure:** disjoint child sets, no direct observed edge inside a
  group; loadings 0.6–1.0; hidden state N(0,1).
- **Hidden counts:** train 2 (child sizes 2–4); validation 3 (sizes 2–3); test 4
  (four child pairs).
- **Interventions:** 16 per graph; every node once plus repeats.
- **Observation:** observed-node severity + hidden offsets + N(0,0.05), clipped
  to [0,1]; graph and hidden nodes hidden.
- **Decoder:** threshold pair scores; connected components of size ≥2. Threshold
  selected on validation ARI.
- **Metrics:** pair AUROC/AP/ECE; ARI; hidden-count accuracy; hidden→observed
  edge F1 under best matching; exact identity recovery.
- **Split:** train families 0/1 (80 graphs each), validation family 2 (40), test
  family 3 (80); disjoint seed ranges.
- **Determinism:** same config reproduces the data digest; default world hash
  unchanged.

## Results — 0134

| Model | ARI | Count | Edge F1 | Exact | Pair AP |
|---|---:|---:|---:|---:|---:|
| correlation | 0.741 | 0.325 | 0.753 | 0.213 | 0.884 |
| combined logistic | 0.749 | 0.350 | 0.717 | 0.312 | 0.896 |
| combined GBDT (selected) | **0.756** | 0.313 | 0.738 | 0.263 | 0.890 |
| combined MLP | 0.776 | 0.287 | 0.740 | 0.263 | 0.911 |

The selected model is chosen by validation ARI; combined MLP has a higher test
ARI but a lower validation ARI and is not re-selected.

## Gates

| Gate | Threshold | 0134 |
|---|---|---|
| H1 task validity | correlation ARI ≥0.50 | pass, 0.741 |
| H2 combined gain | selected ARI ≥ correlation +0.03 | fail, +0.015 |
| H3 identity recovery | selected ARI ≥0.70 | pass, 0.756 |
| H4 hidden count | count accuracy ≥0.40 | fail, 0.313 |
| H5 edge F1 | ≥0.60 | pass, 0.738 |
| H6 exact identity | ≥0.25 | pass, 0.263 |
| H7 pair precision | AP ≥0.80 | pass, 0.890 |
| H8 replay | digest matches | pass |
| H9 frozen hash | default hash unchanged | pass |

## Known pitfalls

- The hidden count is the bottleneck: count accuracy 0.313, and the best
  combined count is 0.350, still below 0.40.
- Exact identity is rare (26.3% of test graphs).
- Correlation is the dominant signal; intervention features without correlation
  are weak.
- Model selection is sensitive: combined MLP has a higher test ARI but a lower
  validation ARI. Do not re-select after test.
- Disjoint child sets only; overlapping children and hidden-hidden edges are a
  separate task.
- Task-layer only; not canonical world state.
- No frozen split, seed, or expected summary.

## Next

1. Keep the challenge; do not lower H2/H4 or tune the decoder on test.
2. A new pre-registration can add count estimation (eigengap, count head, or
   model selection) or overlapping child sets.
3. Do not freeze without a separate decision.
4. Keep the frozen ladder unchanged.

## Version

`factory.causal.hidden-node.v1` / 0.1.0. Not a frozen benchmark.
