# Experiment 0146 — Sixteen-node active intervention scale

- **Status:** preregistered
- **Date:** 2026-12-02
- **Type:** causal / scale diagnostic
- **Task:** `factory.causal.active-intervention-16.v1` (new diagnostic variant; no frozen benchmark)
- **Code:** `src/fabline/harness/active_scale.py`
- **CLI:** `python -m fabline active-scale`
- **Benchmark:** no change; `factory-v0.15` remains frozen
- **Related:** experiment 0110 (10-node standard), 0144/0145 (learned acquisition)

## Question

The frozen 10-node task observes 8/10 nodes, so random is strong and active
selection gains only +0.062 AUROC. Does active selection still help when the
graph has 16 nodes and the budget is 12 (75% coverage, close to the 10-node
ratio)?

## Pilot (disclosed)

- 40 train graphs per family, 20 validation, 40 test; budget 12; new graph
  families; seeds 120000/122000/124000.
- Test: random 0.7708 / 0.6070; active-low 0.8137 / 0.6843 (+0.0429 AUROC);
  active-var 0.7946; oracle-degree 0.8398 / 0.7250.
- The pilot passes the task-validity, active-gain, edge-recovery, precision,
  and calibration gates.

The formal block below is fixed before the post-registration run.

## Method

- 16 nodes; 120 candidate directed pairs (`u < v`).
- Four graph families: four-layer, chain+skip, hub, random-forward.
- Budget 12 sequential interventions; one node per step; noise 0.05.
- Policies: random 12-node subset, active-low, active-high, active-var,
  oracle-degree top 12.
- Pair features/labels: the 0109 on/off/reverse contrast features; label is
  direct-edge presence.
- Split: train families 0/1 (80 graphs each); validation 2 (40); test 3 (80);
  seeds 120000/122000/124000.
- Edge model: logistic regression on the selected policy's train split.
- Metrics: AUROC, AP, accuracy, balanced accuracy, macro-F1, ECE, Brier.
- Replay: policy digests match; frozen world hash unchanged.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | oracle-degree ≥ random +0.05 AUROC |
| H2 active gain | best active ≥ random +0.03 AUROC |
| H3 edge recovery | best active AUROC ≥0.75 |
| H4 precision | best active AP ≥0.60 |
| H5 calibration | best active ECE ≤0.10 |
| H6 replay | policy digests match |
| H7 frozen hash | default world hash unchanged |
| H8 cost | graph counts and policy data reported |

## Freeze rule

- All gates pass: report a positive scale diagnostic; no automatic benchmark
  freeze.
- H2/H3 fail: report a negative scale boundary and close the 16-node line.
- H1 fails: the task variant is not valid.
- H4/H5 fail with H2/H3 pass: report a competitive but unusable recovery.
- Do not tune graph families, budget, seeds, features, or gates on test.
- Do not change the frozen 10-node task or `factory-v0.15`.

## Do not

- Freeze the 16-node variant without a separate decision.
- Retune 0110/0144/0145.
- Compare the 16-node AUROC directly to the 10-node AUROC as if the tasks were
  identical.
