# Experiment 0146 — Sixteen-node active intervention scale

- **Status:** complete (positive scale diagnostic; no benchmark freeze)
- **Date:** 2026-12-02
- **Type:** causal / scale diagnostic
- **Task:** `factory.causal.active-intervention-16.v1` (new diagnostic variant; no frozen benchmark)
- **Code:** `src/fabline/harness/active_scale.py`
- **CLI:** `python -m fabline active-scale`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.15` remains frozen
- **Related:** experiment 0110 (10-node standard), 0144/0145 (learned acquisition)

## Result in one paragraph

**Active selection still helps at 16 nodes, but the gain shrinks.** With 16
nodes and a 12-node budget (75% coverage), active-low reaches test AUROC
**0.8161** / AP **0.6899**, versus random **0.7788** / **0.6187** and
oracle-degree **0.8392** / **0.7256**. The active gain is **+0.0373 AUROC**,
down from +0.062 at 10 nodes, and active-low is 97% of the oracle AUROC. All
eight gates pass. The variant is a positive scale diagnostic, not a frozen
benchmark. **No benchmark freeze.**

## Method

- 16 nodes; 120 candidate directed pairs (`u < v`).
- Four graph families: four-layer, chain+skip, hub, random-forward.
- Budget 12 sequential interventions; one node per step; noise 0.05.
- Policies: random 12-node subset, active-low, active-high, active-var,
  oracle-degree top 12.
- Pair features/labels: on/off/reverse contrast features; label is direct-edge
  presence.
- Split: train families 0/1 (80 graphs each); validation 2 (40); test 3 (80);
  seeds 120000/122000/124000.
- Edge model: logistic regression on the selected policy's train split.
- Replay: policy digests match; frozen world hash unchanged.

## Formal results

| Policy | Test AUROC | Test AP | ECE |
|---|---:|---:|---:|
| oracle-degree | **0.8392** | **0.7256** | 0.033 |
| active-low | **0.8161** | **0.6899** | 0.037 |
| active-var | 0.8010 | 0.6398 | 0.023 |
| random | 0.7788 | 0.6187 | 0.040 |
| active-high | 0.7727 | 0.5802 | 0.036 |

## Gates

| Gate | Result |
|---|---|
| H1 task validity | **pass**, oracle +0.0604 over random |
| H2 active gain | **pass**, +0.0373 over random |
| H3 edge recovery | **pass**, 0.8161 ≥ 0.75 |
| H4 precision | **pass**, AP 0.6899 ≥ 0.60 |
| H5 calibration | **pass**, ECE 0.037 ≤ 0.10 |
| H6 replay | pass |
| H7 frozen hash | pass |
| H8 cost | pass, 280 graphs per policy |

## Interpretation

- **Scale does not remove the active gain, but it shrinks it.** Active-low is
  +0.037 AUROC over random, versus +0.062 on the 10-node task.
- **Random is still strong.** At 75% coverage, random observes most of the
  graph; the oracle gap is only +0.023 over active-low.
- **Active-low remains the best heuristic.** Active-var is second; active-high
  is below random.
- **Not directly comparable to the 10-node AUROC.** Different graph families,
  seeds, and budget ratio; compare gains, not absolute scores.
- **No benchmark change.** `factory-v0.15` and its expected summary are
  unchanged.
- **No learned policy at 16 nodes yet.** A learned acquisition policy is a new
  pre-registration; do not assume the 10-node negative transfers.

## Next

1. Do not tune the 16-node families, budget, seeds, or gates on test.
2. A learned acquisition or VOI policy at 16 nodes is a new pre-registration;
   the task has more headroom than the 10-node one.
3. A freeze decision for the 16-node variant requires a separate scope review.
4. Keep `factory-v0.15` frozen.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/active-scale/` (ignored)
