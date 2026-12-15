# Experiment 0213 — Local sensor-range sweep and transfer

- **Status:** complete (positive sensor-range/transfer boundary diagnostic; all
  gates pass; no benchmark freeze)
- **Date:** 2026-12-16
- **Type:** world #2 / local sensor-range sweep + transfer boundary
- **Task:** `world.drone.crossing-swap.v1` (local-observation view)
- **Code:** `src/fabline/harness/drone_crossing_swap_sensor_sweep.py`
- **CLI:** `python -m fabline drone-crossing-swap-sensor-sweep`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085–0091, experiments 0207–0212

## Result in one paragraph

**Retraining the local policy at any sensor range 20–100 solves the crossing
task, but a range-60 policy transfers poorly across sensor-range mismatch.**
Retrained local DAgger reaches **0.95–1.00 task success / 0 violations** at
every range with min separation 9.67–10.07, while local BC remains weak
(mean 0.21 success). Transferring the range-60 policy gives **0.00 success /
1.00 violations** at range 20, **0.90 / 0.10 violations** at range 40, 0.95 /
0.00 at range 60, and **0.35 / 0.00** at ranges 80/100 (mean steps 1,080.8).
Teacher is 1.00 / 0.00 at every range; independent PD is 0.00 / 1.00. All
eight gates pass; replay exact; no benchmark freeze.

## Method

- Task contract `world.drone.crossing-swap.v1`; separation_min=8.0; task
  success = world success and no violation.
- Local observation 11 features/drone from 0211; only the other-drone
  visibility mask radius changes across sensor ranges.
- Sensor ranges `(20, 40, 60, 80, 100)`; transfer source range 60.
- For each range: train local BC and DAgger on default geometry from 20
  teacher + 2 × 20 DAgger episodes (seeds 31000 / 32000 / 33000); evaluate on
  20 fresh seeds 140150–140169.
- Transfer: final range-60 local DAgger model evaluated with the observation
  mask set to each eval range.
- Baselines: teacher and independent PD on the same eval seeds.
- Replay: range-60 local DAgger on seed 140150.

## Formal results

Baselines: teacher 1.00 / 0.00 violations / min sep 9.87 / score 10.4537 /
291.3 steps; independent 0.00 / 1.00 / min sep 0.01 / score 10.4538.

### Retrained sweep

| Sensor range | Local BC | Local DAgger | DAgger viol | DAgger min sep | DAgger steps | DAgger score |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | 0.25 | **1.00** | 0.00 | 9.84 | 301.9 | 10.4541 |
| 40 | 0.10 | **1.00** | 0.00 | 9.91 | 302.8 | 10.4549 |
| 60 | 0.50 | **0.95** | 0.00 | 9.67 | 359.8 | 9.9537 |
| 80 | 0.10 | **1.00** | 0.00 | 10.07 | 304.7 | 10.4555 |
| 100 | 0.10 | **1.00** | 0.00 | 9.76 | 300.8 | 10.4557 |

### Transfer from range 60

| Eval range | Task success | Violations | Min sep | Steps |
|---:|---:|---:|---:|---:|
| 20 | 0.00 | 1.00 | 3.49 | 292.8 |
| 40 | 0.90 | 0.10 | 7.92 | 314.0 |
| 60 | 0.95 | 0.00 | 9.67 | 359.8 |
| 80 | 0.35 | 0.00 | 9.18 | 1080.8 |
| 100 | 0.35 | 0.00 | 9.18 | 1080.8 |

Rows: teacher 11,704; DAgger per range 74,506–88,184; 5 ranges × 20 seeds;
278.9 s. Replay: train range 60, seed 140150, 292 actions, hash
`268cbef2c96d16133d5c1622631aae509eb40c00bbb08f25a4459d294d4c2d8e`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | ≥0.80, violations ≤0.05 | **pass**, 1.00 / 0.00 |
| H2 independent fails | ≤0.20, violations ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 retrained all ranges | every range ≥0.80, violations ≤0.05, min sep ≥8 | **pass**, 0.95–1.00 / 0.00 / ≥9.67 |
| H4 local BC weak | mean BC ≤0.40 | **pass**, 0.21 |
| H5 transfer low range fails | range 20 ≤0.20, violations ≥0.80 | **pass**, 0.00 / 1.00 |
| H6 transfer high ranges degrade | ranges 80/100 ≤0.50, violations ≤0.05 | **pass**, 0.35 / 0.00 |
| H7 replay/hash | exact | **pass** |
| H8 cost | rows/seconds/episodes/ranges reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Sensor-range retraining works at every tested range.** Even visibility
  only within 20 units yields DAgger 1.00 / 0 violations / min sep 9.84;
  DAgger adapts to the observation contract.
- **Range-60 policy does not transfer across masks.** Shorter range (20)
  removes the cue it expects and causes collisions (0.00 success, 1.00
  violations); longer range (80/100) adds cues it treats badly, slowing
  episodes to 1,080.8 steps and 0.35 success while still safe.
- **Range 40 is a partial transfer edge**: 0.90 success but 0.10 violations
  and min sep 7.92 (<8.0).
- **BC remains weak at every range** (0.10–0.50, mean 0.21); DAgger is doing
  the work.
- **One geometry family, one separation threshold, default task.** Sensor
  range is part of the observation contract, not world state; no canonical
  collision physics and no benchmark freeze.

## Next

1. Separation-threshold sweep or corridor/formation variant.
2. Range-conditioned/robust local observation design (mask augmentation or
   multi-range training).
3. Canonical collision physics only with a separate RFC/ADR.
4. Do not tune sensor ranges, transfer source range, observation features,
   separation_min, teacher gains, model/DAgger budgets, eval seeds, or task.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-crossing-swap.md`](../../tasks/drone-crossing-swap.md)
- Raw results: `results/drone-crossing-swap-sensor-sweep/` (ignored)
