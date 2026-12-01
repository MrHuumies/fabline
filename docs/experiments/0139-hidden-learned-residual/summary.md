# Experiment 0139 — Learned residualization for overlapping hidden children

- **Status:** complete (negative; overlap line closed; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** causal / deployable residualizer audit
- **Task:** `factory.causal.hidden-overlap.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_learned_residual.py`
- **CLI:** `python -m fabline hidden-learned-residual`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0058, experiments 0136–0138

## Result in one paragraph

**The deployable learned residualizer is negative.** A combined GBDT recovers
observed edges with validation macro-F1 **0.714**, but the estimated propagation
is too noisy: NMF on the residual reaches edge F1 **0.404**, hidden-count
accuracy **0.025**, and exact bipartite **0.000**, versus the raw correlation
clique at **0.738 / 0.037 / 0.000**. H1/H2/H7 pass; H3–H6 fail. The oracle
residualization (0138) remains an upper bound, not a deployable method. The
overlap line is closed as a structural challenge. **No benchmark freeze.**

## Data and method

- Same 0136 data: 10 observed nodes; train 2 hidden nodes, validation 3, test 4;
  child sizes 2–4; overlap 0.70; 80/40/80 graphs.
- Stage 1: combined GBDT/logistic on pair features + correlation, trained on
  observed-edge labels; threshold selected on validation macro-F1.
- Stage 2: estimated observed adjacency from the selected threshold; edge
  weights from the on/off contrast feature; propagate severity per intervention;
  subtract from responses.
- Stage 3: NMF on the residual, estimated k via PCA eigengap, threshold selected
  on validation edge F1.
- Baseline: raw correlation clique (0136).

## Formal results

| Policy | Edge F1 | Exact | Count |
|---|---:|---:|---:|
| learned residual NMF | 0.404 | 0.000 | 0.025 |
| correlation clique | **0.738** | 0.000 | 0.037 |

Selected edge model: GBDT. Observed-edge test macro-F1 at threshold: 0.714.

## Gates

| Gate | Result |
|---|---|
| H1 data valid | **pass**, 280 graphs |
| H2 observed edge F1 | **pass**, 0.714 ≥ 0.65 |
| H3 learned residual F1 | **fail**, 0.404 < 0.60 |
| H4 beats clique | **fail**, 0.404 < 0.738 |
| H5 estimated count | **fail**, 0.025 < 0.30 |
| H6 exact residual | **fail**, 0.000 < 0.10 |
| H7 replay/hash | pass |

`standard = false`; `challenge = true`.

## Interpretation

- **Observed-edge recovery is usable, but propagation estimation is not.** The
  GBDT edge macro-F1 is 0.714; the contrast-weight propagation is too crude, and
  the residual destroys the hidden signal.
- **Oracle residualization does not transfer.** 0138's 0.789 edge F1 required
  the true severity; the learned version is 0.404, below the raw clique.
- **The overlap line is closed as a structural challenge.** Pair/clique, factor,
  oracle residualization, and learned residualization all fail exact identity;
  the best exact is 0.000–0.050.
- **No freeze.** Task-layer challenge only; `factory-v0.19` remains current.

## Next

1. Do not retune the edge model, contrast weights, thresholds, or NMF on test.
2. Move to a different coverage axis: full latent graph, multi-agent policies,
   or a larger deep-RL budget.
3. Keep 0136–0139 as the overlap-challenge record.
4. Do not freeze without a separate decision.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/hidden-learned-residual/` (ignored)
