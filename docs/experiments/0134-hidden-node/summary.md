# Experiment 0134 — Hidden-node identity recovery

- **Status:** complete (challenge; threshold-decoder reference for `factory-v0.19`)
- **Date:** 2026-12-01
- **Type:** causal / latent-structure recovery
- **Task:** `factory.causal.hidden-node.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_node.py`
- **CLI:** `python -m fabline hidden-node`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; 0135 later freezes `factory-v0.19` under the count-aware decoder
- **Related:** ADR 0057, experiments 0111–0113, 0129

## Result in one paragraph

**Hidden-node identity is partially recoverable, but the unknown hidden count is
not.** On the 80/40/80 test split with four hidden nodes, the selected combined
GBDT reaches **ARI 0.756**, **edge F1 0.738**, and **exact identity 0.263**, but
only **hidden-count accuracy 0.313**. Correlation alone reaches ARI 0.741 and
edge F1 0.753, so the combined gain (+0.015) misses the +0.03 gate. H2 (combined
gain) and H4 (hidden count) fail; H1, H3, H5, H6, H7, H8, and H9 pass. This is a
**challenge**, not a standard task. No benchmark freeze.

## Data

- 10 observed nodes; 45 candidate pairs.
- Train: two hidden nodes (families 0/1, child sizes 2–4).
- Validation: three hidden nodes (child sizes 2–3).
- Test: four hidden nodes (four disjoint child pairs).
- 16 interventions; loadings 0.6–1.0; hidden state N(0,1); noise N(0,0.05).
- 80 train graphs per family, 40 validation, 80 test; disjoint seed ranges.

## Formal results (test)

| Model | ARI | Count accuracy | Edge F1 | Exact identity | Pair AP |
|---|---:|---:|---:|---:|---:|
| prior | 0.000 | 0.000 | 0.000 | 0.000 | 0.089 |
| correlation | 0.741 | 0.325 | 0.753 | 0.213 | 0.884 |
| intervention logistic | 0.170 | 0.000 | 0.217 | 0.000 | 0.119 |
| intervention GBDT | 0.082 | 0.000 | 0.219 | 0.000 | 0.124 |
| intervention MLP | 0.120 | 0.000 | 0.201 | 0.000 | 0.134 |
| combined logistic | 0.749 | 0.350 | 0.717 | 0.312 | 0.896 |
| combined GBDT (selected) | **0.756** | **0.313** | **0.738** | **0.263** | **0.890** |
| combined MLP | **0.776** | 0.287 | 0.740 | 0.263 | 0.911 |

The selected model is chosen by validation ARI; it picked GBDT. Combined MLP has
a higher test ARI (0.776) but a lower validation ARI, so it was not selected.
That sensitivity is reported but the gates are not re-selected after test.

## Gates

| Gate | Result |
|---|---|
| H1 task validity | **pass**, correlation ARI 0.741 |
| H2 combined gain | **fail**, +0.015 < +0.03 |
| H3 identity recovery | **pass**, 0.756 ≥ 0.70 |
| H4 hidden count | **fail**, 0.313 < 0.40 |
| H5 edge F1 | **pass**, 0.738 ≥ 0.60 |
| H6 exact identity | **pass**, 0.263 ≥ 0.25 |
| H7 pair precision | **pass**, AP 0.890 ≥ 0.80 |
| H8 replay | **pass** |
| H9 frozen hash | **pass** |

`standard = false`; `challenge = true`.

## Interpretation

- **The partition is recoverable; the count is not.** ARI 0.756 and edge F1
  0.738 show that pair structure carries hidden-group information, but the
  threshold/connected-components decoder over/under-segments four hidden nodes
  (count accuracy 0.313; the best combined count is 0.350, still below 0.40).
- **Correlation is the dominant signal.** The selected combined model adds only
  +0.015 ARI over correlation, below the pre-registered +0.03. Combined MLP
  would add +0.035 but was not selected by validation. The intervention pair
  features without correlation are weak (ARI 0.08–0.17).
- **Exact identity is rare.** Only 26.3% of test graphs recover all four hidden
  groups exactly. This is expected for an unknown-count task but far from
  solved.
- **This is a challenge, not a failure of the harness.** H1 is satisfied and the
  metrics are above chance; the remaining gates are the challenge.
- **No freeze.** The task is task-layer and the count gate fails.

## Next

1. Do not lower H2/H4 or tune the decoder/threshold on test.
2. Improve hidden-count estimation (eigengap, model selection, or a count head)
   in a new pre-registration.
3. Extend to overlapping child sets or hidden-hidden edges only as a separate
   task.
4. Keep the frozen ladder unchanged.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/hidden-node/` (ignored)
