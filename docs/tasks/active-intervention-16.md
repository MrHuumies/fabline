# Task card — sixteen-node active intervention

- **Task ID:** `factory.causal.active-intervention-16.v1`
- **Version:** 0.1.0
- **Status:** diagnostic; 0146 positive scale result; learned VOI negative (0147); no frozen benchmark
- **World:** task-layer causal graph; default factory world unchanged
- **Owner:** FABLINE
- **Date:** 2026-12-02
- **ADR:** [`0061-active-intervention-16.md`](../decisions/0061-active-intervention-16.md)
- **Related:** `factory-v0.15` (10-node standard), experiments 0110/0144/0145

## Phenomenon

The frozen 10-node task observes 8/10 nodes, so random is strong. This variant
uses 16 nodes and a 12-node budget (75% coverage, close to the 10-node ratio) to
test whether active selection still helps at scale.

## Contract

- **Graph:** 16 nodes; 120 candidate directed pairs (`u < v`); four families
  (four-layer, chain+skip, hub, random-forward).
- **Budget:** 12 sequential interventions; one node per step.
- **Observation per intervention:** all-node severity + N(0, 0.05), clipped.
- **Policies:** random 12-node subset; active-low; active-high; active-var;
  oracle-degree top 12.
- **Pair features / label:** on/off/reverse contrast features; direct-edge
  presence.
- **Split:** train families 0/1 (80 graphs each); validation 2 (40); test 3
  (80); seeds 120000/122000/124000.
- **Metrics:** AUROC, AP, accuracy, balanced accuracy, macro-F1, ECE, Brier.
- **Determinism:** policy digests match; default world hash unchanged.

## Results — 0146

| Policy | Test AUROC | Test AP | ECE |
|---|---:|---:|---:|
| oracle-degree | **0.8392** | **0.7256** | 0.033 |
| active-low | **0.8161** | **0.6899** | 0.037 |
| active-var | 0.8010 | 0.6398 | 0.023 |
| random | 0.7788 | 0.6187 | 0.040 |
| active-high | 0.7727 | 0.5802 | 0.036 |

Active gain: **+0.0373 AUROC** over random, down from +0.062 at 10 nodes.

## Gates

| Gate | Threshold | 0146 |
|---|---|---|
| H1 task validity | oracle ≥ random +0.05 | pass, +0.060 |
| H2 active gain | best active ≥ random +0.03 | pass, +0.037 |
| H3 edge recovery | best active ≥0.75 | pass, 0.816 |
| H4 precision | AP ≥0.60 | pass, 0.690 |
| H5 calibration | ECE ≤0.10 | pass, 0.037 |
| H6 replay | policy digests match | pass |
| H7 frozen hash | default hash unchanged | pass |
| H8 cost | graphs/data reported | pass |

All eight gates pass; `positive = true`; no benchmark freeze.

## Learned VOI (0147)

A value-of-information regressor labels each candidate by the AUROC after adding
it and completing with active-low.

| Policy | Test AUROC | Test AP | ECE |
|---|---:|---:|---:|
| oracle-degree | **0.8392** | **0.7256** | 0.033 |
| active-low | **0.8161** | **0.6899** | 0.037 |
| **VOI** | **0.8081** | **0.6511** | **0.031** |
| random | 0.7788 | 0.6187 | 0.040 |

VOI gains +0.0293 over random, below the +0.03 gate, and trails active-low by
0.0080. H2/H3 fail; H1/H4/H5/H6/H7/H8 pass. The learned-acquisition line at 16
nodes is closed. See
[`experiments/0147-active-scale-voi`](../experiments/0147-active-scale-voi/summary.md).

## Known pitfalls

- Not directly comparable to the 10-node AUROC; graph families, seeds, and
  budget ratio differ.
- Random remains strong at 75% coverage; the active gain is modest.
- The learned VOI policy is negative at 16 nodes (0147); active-low remains the
  best heuristic.
- The four families and budget 12 are design choices, not tuned per policy.
- Task-layer only; not canonical world state.
- Do not tune the variant on test.

## Next

1. A learned acquisition/VOI policy at 16 nodes is a new pre-registration.
2. A freeze decision requires a separate scope review.
3. Keep `factory-v0.15` frozen.

## Version

`factory.causal.active-intervention-16.v1` / 0.1.0. Not a frozen benchmark.

## Changelog

- 2026-12-02 — positive scale baseline (0146).
- 2026-12-02 — learned VOI negative (0147).
