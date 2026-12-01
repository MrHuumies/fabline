# Experiment 0138 — Oracle DAG residualization for overlapping hidden children

- **Status:** complete (mixed/challenge; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** causal / upper-bound residualization audit
- **Task:** `factory.causal.hidden-overlap.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_residual.py`
- **CLI:** `python -m fabline hidden-residual`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0058, experiments 0136–0137

## Result in one paragraph

**Oracle residualization recovers edge-level overlap signal, but not hidden
count or exact identity.** Subtracting the true observed-DAG propagation before
factor analysis lifts NMF oracle-k edge F1 to **0.789** (clique baseline 0.738),
with PCA 0.732 and factor analysis 0.587. Estimated-k edge F1 is **0.525** for
NMF, 0.496 PCA, 0.485 FA; estimated count is **0.062–0.075**, and exact bipartite
is **0.000–0.050**. H2/H3/H4/H7 pass; **H5 (estimated count) and H6 (exact)**
fail. This is a mixed upper-bound result, not a deployable method: it uses the
generator's true severity component. **No benchmark freeze.**

## Data

- Same 0136 data: 10 observed nodes; train 2 hidden nodes, validation 3, test 4.
- Child sizes 2–4; overlap rate **0.70**; 80/40/80 graphs.
- Residual input: raw response minus the true deterministic intervention
  propagation (`raw - severity`), leaving hidden offsets + noise.

## Formal results

| Method | O-F1 | O-exact | O-count | E-F1 | E-exact | E-count |
|---|---:|---:|---:|---:|---:|---:|
| PCA | 0.732 | 0.013 | 0.938 | 0.496 | 0.000 | 0.075 |
| factor analysis | 0.587 | 0.000 | 0.275 | 0.485 | 0.000 | 0.075 |
| NMF | **0.789** | **0.037** | 0.750 | **0.525** | **0.050** | 0.062 |
| correlation clique | 0.738 | 0.000 | 0.037 | — | — | — |

O = oracle k; E = estimated k. Oracle-k counts are high because the methods emit
k components; they are not identity recovery.

## Gates

| Gate | Result |
|---|---|
| H1 data valid | **pass**, 280 graphs, overlap 0.70 |
| H2 oracle residual F1 | **pass**, 0.789 ≥ 0.75 |
| H3 estimated residual F1 | **pass**, 0.525 ≥ 0.50 |
| H4 residual beats clique | **pass**, 0.789 > 0.738 |
| H5 estimated count | **fail**, 0.062 < 0.30 |
| H6 exact residual | **fail**, 0.050 < 0.10 |
| H7 replay/hash | pass |

`standard = false`; `challenge = true`.

## Interpretation

- **Observed-DAG propagation was part of the 0137 failure.** Removing it lets
  NMF reach 0.789 edge F1, above the clique baseline.
- **Edge signal is not identity.** The count and exact gates still fail; the
  residual low-rank model does not recover the hidden sets, only some edges.
- **Oracle residualization is not deployable.** It uses the true severity
  component. A learned residualizer needs observed-edge recovery first, which is
  a separate hard problem.
- **Estimated k remains weak.** Edge F1 0.49–0.53, count 0.06–0.08.
- **No freeze.** Mixed method result on a task-layer challenge.

## Next

1. Do not tune thresholds, k range, or factor rotations on test.
2. A new pre-registration can try a learned residualizer + count-aware bipartite
   model, or close the overlap line as a structural challenge.
3. Full latent graphs with hidden-hidden edges remain a separate task.
4. Do not freeze without a separate decision.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/hidden-residual/` (ignored)
