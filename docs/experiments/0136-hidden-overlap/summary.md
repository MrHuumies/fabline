# Experiment 0136 — Overlapping hidden children audit

- **Status:** complete (challenge; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** causal / latent-structure audit
- **Task:** `factory.causal.hidden-overlap.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_overlap.py`
- **CLI:** `python -m fabline hidden-overlap`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0058, experiments 0134–0135

## Result in one paragraph

**Overlapping hidden children break exact identity recovery.** The selected
combined MLP reaches **edge F1 0.716** and **pair AP 0.650**, but **hidden-count
accuracy 0.200** and **exact bipartite recovery 0.000**. Correlation has the
best edge F1 (0.738) but almost no exact/count signal; GBDT has the best AP
(0.672) and count (0.263), still below the count gate. H1/H2/H3/H6/H7 pass;
H4 (count ≥0.30) and H5 (exact ≥0.10) fail. This is a **challenge**, not a
standard task. No benchmark freeze.

## Data

- 10 observed nodes; 45 candidate pairs.
- Train 2 hidden nodes, validation 3, test 4.
- Child sets of size 2–4; overlap rate **0.70**; no duplicate sets; union ≤9.
- 16 interventions; loadings 0.6–1.0; hidden state N(0,1); noise N(0,0.05).
- 80 train graphs per family, 40 validation, 80 test; seeds 150000/151000,
  152000, 153000.
- Pair positive rate 0.104.

## Formal results

| Model | Edge F1 | Exact | Count | Pair AP |
|---|---:|---:|---:|---:|
| correlation | **0.738** | 0.000 | 0.037 | 0.507 |
| combined logistic | 0.691 | 0.000 | 0.212 | 0.618 |
| combined GBDT | 0.687 | 0.000 | **0.263** | **0.672** |
| combined MLP (selected) | 0.716 | 0.000 | 0.200 | 0.650 |

Selected by validation edge F1. Predicted maximal-clique counts average 5–6
against a true count of 4.

## Gates

| Gate | Result |
|---|---|
| H1 data valid | **pass**, overlap 0.70, k 2/3/4 |
| H2 pair AP | **pass**, 0.650 ≥ 0.55 |
| H3 edge F1 | **pass**, 0.716 ≥ 0.60 |
| H4 hidden count | **fail**, 0.200 < 0.30 |
| H5 exact bipartite | **fail**, 0.000 < 0.10 |
| H6 replay/hash | pass |
| H7 reported | pass |

`standard = false`; `challenge = true`.

## Interpretation

- **Edge-level signal survives overlap.** Co-membership edges are recoverable at
  F1 0.72–0.74; the pair model AP is 0.65–0.67.
- **Identity does not.** Maximal cliques over/under-segment the hidden sets;
  exact recovery is zero and hidden count is 0.20–0.26.
- **A partition decoder is the wrong object.** Overlapping groups require a
  bipartite graph; clique reconstruction from noisy pair edges is ambiguous.
- **Correlation vs supervised pair models split the metrics.** Correlation has
  the best edge F1, GBDT the best count/AP; neither recovers exact identity.
- **No freeze.** The task is a task-layer challenge with exact recovery unsolved.

## Next

1. Keep the challenge; do not lower H4/H5 or tune the clique decoder on test.
2. A new pre-registration can try factor analysis/NMF on the response covariance
   or a count-aware bipartite decoder.
3. Full latent graphs with hidden-hidden edges are a separate task.
4. Do not freeze without a separate decision.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/hidden-overlap/` (ignored)
