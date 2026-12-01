# Experiment 0137 — Factor/NMF hidden-overlap audit

- **Status:** complete (negative; challenge remains; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** causal / latent-factor method audit
- **Task:** `factory.causal.hidden-overlap.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_factor.py`
- **CLI:** `python -m fabline hidden-factor`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0058, experiments 0136

## Result in one paragraph

**Low-rank factor models do not recover overlapping hidden identities.** With
oracle hidden count, PCA, factor analysis, and NMF reach **edge F1 0.560 / 0.537
/ 0.563**, all below the 0136 correlation clique baseline **0.738**; exact
bipartite recovery is **0.000** for all. With estimated k (PCA eigengap), edge
F1 falls to **0.378–0.415** and hidden-count accuracy to **0.025–0.100**. H2–H5
fail; H1/H6/H7 pass. The low-rank factor line is closed; overlapping identity
remains a challenge. **No benchmark freeze.**

## Data

- Same 0136 data: 10 observed nodes; train 2 hidden nodes, validation 3, test 4.
- Child sets of size 2–4; overlap rate **0.70**; 80/40/80 graphs.
- 16 interventions; noise 0.05.

## Formal results

| Method | Oracle F1 | Oracle exact | Oracle count | Est-k F1 | Est-k exact | Est-k count |
|---|---:|---:|---:|---:|---:|---:|
| PCA | 0.560 | 0.000 | 0.925 | 0.405 | 0.000 | 0.100 |
| factor analysis | 0.537 | 0.000 | 0.725 | 0.378 | 0.000 | 0.025 |
| NMF | 0.563 | 0.000 | 0.762 | 0.415 | 0.000 | 0.087 |
| correlation clique | **0.738** | 0.000 | 0.037 | — | — | — |

Oracle count is high because the oracle-k methods emit k components; it is not
identity recovery. NMF's count is similarly oracle-k-trivial.

## Gates

| Gate | Result |
|---|---|
| H1 data valid | **pass**, 280 graphs, overlap 0.70 |
| H2 oracle-k factor F1 | **fail**, best 0.563 < 0.60 |
| H3 estimated-k factor F1 | **fail**, best 0.415 < 0.50 |
| H4 factor beats clique | **fail**, 0.563 < 0.738 |
| H5 estimated-k count | **fail**, best 0.100 < 0.30 |
| H6 replay/hash | pass |
| H7 reported | pass |

`standard = false`; `challenge = true`.

## Interpretation

- **Observed DAG propagation pollutes the low-rank signal.** Centered responses
  contain both hidden-factor and intervention-propagation structure; PCA/FA/NMF
  components do not line up with the hidden child sets.
- **Oracle k is not enough.** Even with the true hidden count, factor edge F1 is
  0.54–0.56, below the clique baseline 0.738.
- **Estimated k is worse.** PCA eigengap underestimates the hidden count; edge
  F1 is 0.38–0.42 and count accuracy is 0.03–0.10.
- **NMF's count is trivial.** Emitting k components gives oracle-k count, not
  identity; exact is still zero.
- **Close the low-rank factor line.** The next overlapping-identity attempt
  needs a structural/bipartite model or explicit observed-DAG adjustment, not
  another factor rotation.

## Next

1. Do not tune factor rotations, k range, or NMF settings on test.
2. Keep the 0136 clique baseline as the overlap reference.
3. A new pre-registration can try observed-DAG residualization or a
   count-aware bipartite/graph model.
4. Full latent graphs with hidden-hidden edges remain a separate task.
5. Do not freeze without a separate decision.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/hidden-factor/` (ignored)
