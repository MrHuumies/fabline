# Experiment 0214 — Range-augmented local separation training

- **Status:** complete (positive range-augmented local DAgger; all gates pass;
  no benchmark freeze)
- **Date:** 2026-12-16
- **Type:** world #2 / multi-sensor-range local BC/DAgger training
- **Task:** `world.drone.crossing-swap.v1` (local-observation view)
- **Code:** `src/fabline/harness/drone_crossing_swap_range_augmented.py`
- **CLI:** `python -m fabline drone-crossing-swap-range-augmented`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085–0092, experiments 0207–0213

## Result in one paragraph

**One range-augmented local DAgger policy handles every sensor mask 20–100.**
Trained on cycled masks (25 teacher + 2 × 25 DAgger episodes; 14,630 → 97,516
rows), augmented local DAgger reaches **1.00 task success / 0.00 violations**
at every range with min separation 9.87–10.16 and 293.2–295.9 steps. The
range-60 control transfers poorly: 0.00 success / 1.00 violations at range
20, 0.95 / 0.05 violations at 40, 0.75 at 60, and 0.20 / 0.00 at 80/100
(1,256.8 steps). Augmented BC is weak (0.05–0.30, mean 0.17). Teacher 1.00 /
0.00; independent 0.00 / 1.00. All nine gates pass; replay exact; no benchmark
freeze.

## Method

- Task contract `world.drone.crossing-swap.v1`; separation_min=8.0; task
  success = world success and no violation.
- Local observation 11 features/drone from 0211; visibility mask radius varies.
- Control: fixed range-60 local BC/DAgger (20 teacher + 2 × 20 episodes; seeds
  31000 / 32000 / 33000; 74,506 rows final).
- Augmented: 25 teacher + 2 × 25 DAgger episodes cycling masks
  `(20,40,60,80,100)` (five episodes per mask per block); during DAgger the
  student uses the episode's mask; same MLP; seeds 31000 / 32000 / 33000;
  97,516 rows final.
- Evaluation: masks 20/40/60/80/100 × fresh seeds 150150–150169; control
  transfer, augmented BC, augmented DAgger; teacher and independent baselines.
- Replay: augmented DAgger with mask 60 on seed 150150.

## Formal results

Baselines: teacher 1.00 / 0.00 violations / min sep 9.87 / score 10.4331 /
292.8 steps; independent 0.00 / 1.00 / min sep 0.02.

| Sensor range | Control transfer | Augmented BC | Augmented DAgger | DAgger viol | DAgger min sep | DAgger steps |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | 0.00 | 0.10 | **1.00** | 0.00 | 9.87 | 295.1 |
| 40 | 0.95 | 0.05 | **1.00** | 0.00 | 10.08 | 295.9 |
| 60 | 0.75 | 0.30 | **1.00** | 0.00 | 10.16 | 295.0 |
| 80 | 0.20 | 0.20 | **1.00** | 0.00 | 10.02 | 293.2 |
| 100 | 0.20 | 0.20 | **1.00** | 0.00 | 10.02 | 293.2 |

Rows: control 74,506; augmented 14,630 teacher / 97,516 final; 5 ranges × 20
seeds; 193.6 s. Replay: augmented mask 60, seed 150150, 306 actions, hash
`93ab17c69ec8f012c30765428a3ca284ad9aadccffa2500734940140fd109ccc`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | ≥0.80, violations ≤0.05 | **pass**, 1.00 / 0.00 |
| H2 independent fails | ≤0.20, violations ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 augmented all ranges | every range ≥0.80, violations ≤0.05, min sep ≥8 | **pass**, 1.00 / 0.00 / ≥9.87 |
| H4 augmented over control mismatch | mean non-60 ≥ control +0.30 | **pass**, 1.00 vs 0.3375 (+0.66) |
| H5 range-60 preserved | augmented at 60 ≥0.80 | **pass**, 1.00 |
| H6 augmented BC weak | mean BC ≤0.40 | **pass**, 0.17 |
| H7 control transfer fails | range 20 fails; 80/100 ≤0.50 | **pass**, 0.00; 0.20 |
| H8 replay/hash | exact | **pass** |
| H9 cost | rows/seconds/episodes/ranges reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Range augmentation fixes the range-60 transfer failure.** A single model
  reaches 1.00 / 0 violations at all five masks, including range 20 where the
  range-60 policy fails with 1.00 violations.
- **DAgger is still required.** Augmented BC is 0.05–0.30 task success with
  0.25–0.80 violations; the augmented DAgger mean is 1.00 vs 0.17 BC.
- **Control transfer failure reproduces on fresh seeds.** Range-60 control at
  range 20: 0.00 / 1.00 violations; at 80/100: 0.20 success, 1,256.8 steps.
- **One geometry family, one separation threshold, five masks.** No canonical
  collision physics and no benchmark freeze.

## Next

1. Separation-threshold sweep or corridor/formation variant.
2. Combined geometry + range augmentation / unseen mask tests.
3. Canonical collision physics only with a separate RFC/ADR.
4. Do not tune masks, control range, observation features, separation_min,
   teacher gains, model/DAgger budgets, eval seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-crossing-swap.md`](../../tasks/drone-crossing-swap.md)
- Raw results: `results/drone-crossing-swap-range-augmented/` (ignored)
