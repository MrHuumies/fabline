# Experiment 0213 — Local sensor-range sweep and transfer

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / local sensor-range sweep + transfer boundary
- **Task:** `world.drone.crossing-swap.v1` (local-observation view)
- **Code:** `src/fabline/harness/drone_crossing_swap_sensor_sweep.py`
- **CLI:** `python -m fabline drone-crossing-swap-sensor-sweep`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085–0091, experiments 0207–0212

## Question

How does the factored local separation policy depend on the other-drone
visibility sensor range? If retrained at ranges 20–100, does local DAgger
still solve separation? Does a policy trained at range 60 transfer to
different evaluation sensor ranges?

## Pilot (disclosed)

Fresh eval seeds 140150–140169; default crossing geometry, separation_min 8.0;
local observation masks the other drone outside the configured sensor range.
20 teacher + 2 × 20 DAgger episodes per sensor range; seeds 31000 / 32000 /
33000; same MLP. Baselines: teacher 1.00 / 0.00 violations / min sep 9.87 /
291.3 steps; independent 0.00 / 1.00 / min sep 0.01.

| Sensor range | Retrained BC | Retrained DAgger | DAgger viol | DAgger min sep | DAgger steps |
|---:|---:|---:|---:|---:|---:|
| 20 | 0.25 | **1.00** | 0.00 | 9.84 | 301.9 |
| 40 | 0.10 | **1.00** | 0.00 | 9.91 | 302.8 |
| 60 | 0.50 | **0.95** | 0.00 | 9.67 | 359.8 |
| 80 | 0.10 | **1.00** | 0.00 | 10.07 | 304.7 |
| 100 | 0.10 | **1.00** | 0.00 | 9.76 | 300.8 |

Transfer of the range-60 policy across evaluation sensor ranges:

| Eval range | Task success | Violations | Min sep | Steps |
|---:|---:|---:|---:|---:|
| 20 | 0.00 | 1.00 | 3.49 | 292.8 |
| 40 | 0.90 | 0.10 | 7.92 | 314.0 |
| 60 | 0.95 | 0.00 | 9.67 | 359.8 |
| 80 | 0.35 | 0.00 | 9.18 | 1080.8 |
| 100 | 0.35 | 0.00 | 9.18 | 1080.8 |

Pilot shows retraining at any range 20–100 solves the task (0.95–1.00),
while zero-shot transfer from range 60 fails or slows under range mismatch.

## Method

- Task contract `world.drone.crossing-swap.v1`; separation_min=8.0; task
  success = world success and no violation.
- Local observation 11 features/drone from 0211; the only change across ranges
  is the visibility mask radius `sensor_range`.
- Sensor ranges `(20, 40, 60, 80, 100)`; transfer source range 60.
- For each range, train local BC and DAgger on default geometry from 20
  teacher + 2 × 20 DAgger episodes (seeds 31000 / 32000 / 33000); evaluate
  local BC/Dagger on 20 fresh seeds 140150–140169.
- Transfer: take the final range-60 local DAgger model and evaluate its
  observation mask at every range in the sweep.
- Baselines: teacher and independent on the same eval seeds.
- Replay: range-60 local DAgger on seed 140150; exact state hash.
- No change to canonical world/task/contracts; no canonical collision physics.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | ≥0.80 and violations ≤0.05 |
| H2 independent fails | success ≤0.20 and violations ≥0.80 |
| H3 retrained all ranges | every range DAgger success ≥0.80, violations ≤0.05, min sep ≥8 |
| H4 local BC weak | mean retrained BC success ≤0.40 |
| H5 transfer low range fails | transfer at range 20 success ≤0.20, violations ≥0.80 |
| H6 transfer high ranges degrade | transfer at ranges 80/100 success ≤0.50, violations ≤0.05 |
| H7 replay/hash | exact |
| H8 cost | rows/seconds/episodes/ranges reported |

## Freeze rule

- All gates pass: sensor-range boundary map confirmed; no benchmark freeze.
- H1/H2 fail: task/baseline invalid; stop.
- H3 fail: retraining does not solve a range; report negative/mixed.
- H4–H6 fail: transfer claim differs; report grid honestly.
- H7/H8 fail: determinism/reporting issue; fix before interpreting.
- Do not tune sensor ranges, transfer source range, observation features,
  separation_min, teacher gains, model/DAgger budgets, eval seeds, or task.

## Do not

- Add canonical collision physics, new task variants, or benchmark freeze.
- Tune on eval seeds.
- Mix drone and factory scores.
