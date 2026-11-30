# Experiment 0124 — Neural conditional layout policy

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** functional / conditional policy
- **Task:** `factory.layout.conditional.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/layout_conditional_neural.py`
- **CLI:** `python -m fabline layout-conditional-neural`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118–0123

## Question

Does the 0122-style action MLP, trained **only on maximum-throughput layouts**,
materially beat the high-throughput frequency policy while preserving diversity
and novelty? The functional target exists (0123); this tests whether the
existing action policy transfers to it.

## Method

- Features: target one-hot, budget, step, belt count, previous kind/index
  (identical to 0122).
- Model: MLP 64×64; kind head 2, index head 32; Adam 1e-3; 60 epochs.
- Training rows: actions from layouts whose flow throughput equals the maximum
  only. One conditional model across all four configurations.
- Sampling: restrict kind to budget-allowed actions and index to existing belts;
  validity is guaranteed by construction.
- Baselines: random grammar, high-throughput frequency (0123), spine oracle
  (scripted ceiling).
- Metrics: validity, maximum-throughput success, unique ratio among successes,
  novelty against all training layouts.

## Seeds and blocks

- Train: 2,000 layouts per configuration, seeds 70,000–71,999.
- Pilot evaluation: 200 samples, seeds 80,000; used only to size the effect.
- Formal evaluation: 200 samples, fresh seeds 90,000.
- The formal model and baselines are recomputed on the fresh block; the pilot
  is disclosed below and does not select the formal seeds.

## Pilot (seeds 80,000)

| Configuration | Frequency success | Neural success | Oracle |
|---|---:|---:|---:|
| ingot 14 | 0.500 | 0.545 | 1.000 |
| gear 16 | 0.455 | 0.485 | 1.000 |
| ingot 20 | 0.630 | 0.640 | 1.000 |
| gear 22 | 0.490 | 0.425 | 1.000 |

Pilot mean success: frequency 0.519, neural 0.524 (+0.005). The neural policy
is a near-tie, slightly better on three configurations and worse on gear 22.
The pilot does not support a material-gain claim.

## Gates

| Gate | Threshold |
|---|---|
| H1 neural validity | ≥0.99 on every configuration |
| H2 material success gain | neural mean ≥ frequency mean + 0.05 |
| H3 no material regression | neural success ≥ frequency − 0.05 on every configuration |
| H4 diversity | neural unique ratio ≥0.80 × frequency unique ratio |
| H5 novelty | neural novelty ≥0.80 × frequency novelty |
| H6 oracle ceiling | spine oracle success ≥0.99 |
| H7 reported | configs, budget, and ceiling reported |

## Freeze rule

- All gates pass: report a positive conditional policy baseline. Still do not
  freeze a benchmark unless a separate freeze decision is justified.
- H2 or H3 fails: report a negative/mixed boundary. Do not tune features,
  epochs, model width, or seeds. The next method is a layout-aware graph or
  spine-feature model.
- H1 fails: invalid audit; fix it first.
- H6 fails: the oracle/flow model is wrong; fix it before any model claim.

## Analysis

- Report success, validity, unique ratio, and novelty for random, frequency,
  neural, and oracle.
- Compare neural vs frequency directly, not only vs random.
- Report the gap to the oracle.
- Positive/negative results go first.
- This is a method audit, not a new benchmark task.

## Do not

- Tune the flow capacities or the training filter to make the neural policy win.
- Retune 0122's task-distribution policy or 0123's frequency baseline.
- Call the neural policy a graph model; it sees no explicit layout structure
  beyond belt count and the previous action.
- Freeze a benchmark on a near-tie.
