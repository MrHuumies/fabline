# Experiment 0140 — Full latent-graph feasibility audit

- **Status:** complete (challenge; full-graph line closed; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** causal / latent-graph identifiability audit
- **Task:** `factory.causal.hidden-graph.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/hidden_graph.py`
- **CLI:** `python -m fabline hidden-graph`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** ADR 0059, experiments 0136–0139

## Result in one paragraph

**The full latent-graph skeleton is not recoverable with orthogonal factor
analysis.** Oracle hidden states recover the hidden skeleton at F1 **0.745**,
but factor analysis on oracle-residualized responses recovers hidden→observed
children at **0.622** and the hidden skeleton at **0.000**; exact combined graph
is **0.000**. H1/H2/H3/H6/H7 pass; H4 (skeleton ≥0.40) and H5 (exact ≥0.10) fail.
The full-graph line is closed for the current observation contract. **No
benchmark freeze.**

## Data

- 10 observed nodes; hidden count 2/3/4 by split.
- Disjoint child sets of size 2–3; hidden tree with weights 0.6–1.0.
- 16 interventions; observed DAG propagation + hidden loadings; noise 0.05.
- 80/40/80 graphs; seeds 180000/181000, 182000, 183000.
- Factor input uses oracle residualization (`raw - true severity`) and oracle
  hidden count. This is an upper bound, not a deployable method.

## Formal results

| Stage | Hidden→obs F1 | Hidden skeleton F1 | Exact |
|---|---:|---:|---:|
| oracle hidden states | — | **0.745** | — |
| factor analysis | 0.622 | **0.000** | 0.000 |

## Gates

| Gate | Result |
|---|---|
| H1 data valid | **pass**, 280 graphs |
| H2 oracle skeleton | **pass**, 0.745 |
| H3 hidden→observed | **pass**, 0.622 |
| H4 hidden skeleton | **fail**, 0.000 |
| H5 exact graph | **fail**, 0.000 |
| H6 replay/hash | pass |
| H7 reported | pass |

`standard = false`; `challenge = true`.

## Interpretation

- **Child sets are recoverable; hidden connectivity is not.** Factor loadings
  identify observed membership, but factor rotations do not preserve the hidden
  tree.
- **The failure is representational.** Thresholds and rotations were selected on
  validation; the hidden skeleton remains zero.
- **Direction is out of scope.** The task evaluates the skeleton only; observed
  interventions cannot identify hidden-edge direction without extra assumptions.
- **The oracle upper bound shows the data are informative.** True hidden states
  recover the skeleton at 0.745, so the issue is the learned representation, not
  the simulation.
- **No freeze.** Task-layer challenge; `factory-v0.19` remains current.

## Next

1. Do not tune factor thresholds/rotations on test.
2. A new pre-registration would need an oblique/structural equation model with
   identifiability constraints or hidden interventions.
3. Otherwise move to multi-agent policies or a larger deep-RL budget.
4. Keep 0136–0140 as the latent-graph challenge record.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/hidden-graph/` (ignored)
