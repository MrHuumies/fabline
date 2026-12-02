# Experiment 0147 — Value-of-information acquisition at 16 nodes

- **Status:** complete (negative; learned acquisition at the 16-node scale is
  closed; no benchmark freeze)
- **Date:** 2026-12-02
- **Type:** causal / learned active design at scale
- **Task:** `factory.causal.active-intervention-16.v1` (diagnostic variant)
- **Code:** `src/fabline/harness/active_scale_voi.py`
- **CLI:** `python -m fabline active-scale-voi`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.15` remains frozen; the 16-node variant
  is not frozen
- **Related:** experiments 0110, 0145 (VOI at 10 nodes), 0146 (16-node baseline)

## Result in one paragraph

**VOI does not beat active-low at 16 nodes and misses the random-gain gate.**
VOI reaches test AUROC **0.8081** / AP **0.6511**, versus random **0.7788** /
**0.6187**, active-low **0.8161** / **0.6899**, and oracle-degree **0.8392** /
**0.7256**. The gain over random is **+0.0293**, just below the +0.03 gate; it
trails active-low by **0.0080**. H1/H4/H5/H6/H7/H8 pass; H2/H3 fail. The
learned-acquisition line at the 16-node scale is closed. **No benchmark
freeze.**

## Method

- Same 16-node task, families, splits, budget 12, noise 0.05 as 0146.
- Reference edge model: logistic model on random-policy training responses.
- Training states: 10 random source sets per training graph, sizes 1–11;
  15,965 state/candidate rows.
- Candidate label: complete sources + candidate to budget with active-low;
  score with the reference model; label is AUROC against the true adjacency.
- Features: state response mean/variance/max/min, padded source flags, step
  fraction, candidate one-hot, candidate response mean/variance/max/min.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0.
- Execution: greedy predicted-VOI selection; no graph access.
- Edge recovery: logistic pair model trained on the VOI policy's train split;
  evaluated on validation/test.
- Baselines: random, active-low, active-var, oracle-degree from 0146.

## Formal results

| Policy | Test AUROC | Test AP | ECE |
|---|---:|---:|---:|
| oracle-degree | **0.8392** | **0.7256** | 0.033 |
| active-low | **0.8161** | **0.6899** | 0.037 |
| **VOI** | **0.8081** | **0.6511** | **0.031** |
| active-var | 0.8010 | 0.6398 | 0.023 |
| random | 0.7788 | 0.6187 | 0.040 |

## Gates

| Gate | Result |
|---|---|
| H1 task validity | **pass**, oracle +0.0604 over random |
| H2 VOI gain | **fail**, +0.0293 < +0.03 |
| H3 beats active-low | **fail**, 0.8081 < 0.8161 (−0.0080) |
| H4 edge recovery | **pass**, 0.808 ≥ 0.75 |
| H5 precision | **pass**, AP 0.651 ≥ 0.60 |
| H6 calibration | **pass**, ECE 0.031 ≤ 0.10 |
| H7 replay/hash | pass |
| H8 cost reported | pass, 15,965 rows / 160 graphs / 274.1 s |

`negative = true`; no benchmark freeze.

## Interpretation

- **Active-low remains the best heuristic at 16 nodes.** It is 97% of the
  oracle-degree AUROC and 0.008 ahead of VOI.
- **VOI improves calibration and precision but not enough.** ECE 0.031 is
  better than random/active-low, but the AUROC gain over random misses the gate.
- **The 10-node near-tie repeats at scale.** The VOI objective recovers the
  heuristic, but the remaining headroom is not captured by candidate ranking.
- **No benchmark change.** The 16-node variant and `factory-v0.15` are
  unchanged.
- **Close the line.** Do not tune labels, features, completion policy, model,
  or gates on test. A different objective or graph family is a new
  pre-registration.

## Next

1. Do not retune 0147, 0146, 0145, or 0110.
2. A different acquisition objective, graph family, or latent-node active design
   is a new pre-registration.
3. Keep active-low as the standard; 0144/0145/0147 are the learned-design
   boundaries.
4. Do not freeze without a separate decision.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/active-scale-voi/` (ignored)
