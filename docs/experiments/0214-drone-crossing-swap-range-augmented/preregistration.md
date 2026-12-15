# Experiment 0214 — Range-augmented local separation training

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / multi-sensor-range local BC/DAgger training
- **Task:** `world.drone.crossing-swap.v1` (local-observation view)
- **Code:** `src/fabline/harness/drone_crossing_swap_range_augmented.py`
- **CLI:** `python -m fabline drone-crossing-swap-range-augmented`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085–0092, experiments 0207–0213

## Question

Can one local separation policy trained with cycled sensor ranges 20–100
handle all visibility masks, avoiding the range-mismatch failures of the
range-60 policy (0213) without per-range retraining?

## Pilot (disclosed)

Fresh eval seeds 150150–150169; default crossing geometry; separation_min 8.0;
local 11-feature observation; sensor masks 20/40/60/80/100. Control: range-60
local DAgger with 20 teacher + 2 × 20 episodes (seeds 31000 / 32000 / 33000).
Augmented: 25 teacher + 2 × 25 DAgger episodes cycling all five masks (student
mask matches episode mask); seeds 31000 / 32000 / 33000; same MLP. Teacher is
1.00 / 0.00 violations on all masks; independent is 0.00 / 1.00.

| Variant | Control transfer task | Augmented BC task | Augmented DAgger task | DAgger viol | DAgger min sep | DAgger steps |
|---|---:|---:|---:|---:|---:|---:|
| range 20 | 0.00 | 0.10 | **1.00** | 0.00 | 9.87 | 295.1 |
| range 40 | 0.95 | — | **1.00** | 0.00 | 10.08 | 295.9 |
| range 60 | 0.75 | 0.30 | **1.00** | 0.00 | 10.16 | 295.0 |
| range 80 | 0.20 | — | **1.00** | 0.00 | 10.02 | 293.2 |
| range 100 | 0.20 | 0.20 | **1.00** | 0.00 | 10.02 | 293.2 |

Pilot DAgger round 1 is 0.95 at range 20, 1.00 elsewhere; round 2 is 1.00 on
all masks. Augmented rows 14,630 → 97,516. Control transfer at range 20 is
0.00 / 1.00 violations; range 80/100 is 0.20 / 0.00.

## Method

- Task contract `world.drone.crossing-swap.v1`; separation_min=8.0; task
  success = world success and no violation.
- Local observation 11 features/drone from 0211; sensor mask radius varies
  during augmented training and evaluation.
- Control: fixed range-60 local BC/DAgger, 20 teacher + 2 × 20 episodes; same
  as 0213.
- Augmented: 25 teacher + 2 × 25 DAgger episodes cycling masks
  `(20,40,60,80,100)`; during DAgger student uses the episode's mask; seeds
  31000 / 32000 / 33000; same MLP; output policy evaluated at each mask.
- Evaluate control transfer, augmented BC, augmented DAgger on every mask ×
  fresh eval seeds 150150–150169; teacher and independent baselines.
- Replay: augmented DAgger with mask 60 on seed 150150; exact state hash.
- No change to canonical world/task/contracts; no canonical collision physics.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | ≥0.80, violations ≤0.05 |
| H2 independent fails | success ≤0.20, violations ≥0.80 |
| H3 augmented all ranges | every range success ≥0.80, violations ≤0.05, min sep ≥8 |
| H4 augmented over control mismatch | mean success over masks !=60 ≥ control mean +0.30 |
| H5 range-60 preserved | augmented at range 60 success ≥0.80 |
| H6 augmented BC weak | mean augmented BC success ≤0.40 |
| H7 control transfer fails | control at range 20 success ≤0.20, violations ≥0.80; control at 80/100 success ≤0.50, violations ≤0.05 |
| H8 replay/hash | exact |
| H9 cost | rows/seconds/episodes/ranges reported |

## Freeze rule

- All gates pass: range-augmented local training handles all masks; no
  benchmark freeze.
- H1/H2 fail: task/baseline invalid; stop.
- H3–H7 fail: augmentation claim differs; report honestly without test tuning.
- H8/H9 fail: determinism/reporting issue; fix before interpreting.
- Do not tune sensor masks, control range, observation features,
  separation_min, teacher gains, model/DAgger budgets, eval seeds, or task.

## Do not

- Add canonical collision physics, new task variants, or benchmark freeze.
- Tune on eval seeds.
- Mix drone and factory scores.
