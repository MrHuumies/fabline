# Experiment 0208 — Learned separation baseline on crossing-swap

- **Status:** complete (positive learned separation baseline: BC weak, DAgger
  recovers near teacher; all gates pass; no benchmark freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / learned separation BC/DAgger baseline
- **Task:** `world.drone.crossing-swap.v1`
- **Code:** `src/fabline/harness/drone_crossing_swap_bc.py`
- **CLI:** `python -m fabline drone-crossing-swap-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085, ADR 0086, experiment 0207

## Result in one paragraph

**Naive BC fails separation; DAgger recovers near-teacher passing.** A
centralized MLP trained to clone the separation-aware teacher on 20 episodes
reaches only **0.10 task success** with **0.55 violations** and min separation
0.013. Two DAgger rounds lift it to **0.95 task success / 0.00 violations /
min separation 9.90 / score 9.9476** (round 1: 0.25 success, min sep 8.37;
round 2: 0.95). The scripted teacher is 1.00 / 0.00 / 9.94 / 10.4491; independent
PD is 0.00 / 1.00 / 0.005. All nine gates pass; replay exact; no benchmark
freeze.

## Method

- Task contract: `world.drone.crossing-swap.v1` per RFC 0049; task-layer
  `separation_min=8.0`; task success = world success and no violation.
- Teacher: separation-aware PD (`kp=0.2`, `kd=0.5`, avoid radius 60, repulsion
  1.0, side gain 3.0).
- Policy: observation `world.observe()` (20 features) → 4D action (2 drones ×
  2); `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`; clipped to `[-1, 1]`.
- BC: 20 teacher episodes seeds 31000–31019 (5,852 rows).
- DAgger: 2 rounds × 20 episodes with student rollouts and teacher labels on
  seeds 32000–32019 and 33000–33019; retrain on all rows (round 1: 32,230
  rows; round 2: 52,821 rows).
- Evaluation: 20 seeds; independent PD, separation-aware teacher, hover,
  random, BC, and final DAgger.
- Replay: final DAgger policy seed 110150.

## Formal results

| Policy | Score | Task success | World success | Violations | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|
| independent | 10.4492 | 0.00 | 1.00 | 1.00 | 0.01 | 239.2 |
| separation-aware | 10.4491 | 1.00 | 1.00 | 0.00 | 9.94 | 291.3 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 54.75 | 1500.0 |
| random | -0.0221 | 0.00 | 0.00 | 0.00 | 19.82 | 1500.0 |
| BC | 1.0042 | 0.10 | 0.10 | 0.55 | 0.01 | 1382.8 |
| **DAgger** | **9.9476** | **0.95** | **0.95** | **0.00** | **9.90** | **368.8** |

### DAgger rounds

| Round | Rows | Task success | Violations | Min min sep |
|---:|---:|---:|---:|---:|
| 1 | 32,230 | 0.25 | 0.00 | 8.37 |
| 2 | 52,821 | 0.95 | 0.00 | 9.90 |

Rows: 5,852 teacher / 52,821 final DAgger; 48.1 s. Replay: seed 110150, final
DAgger, 294 actions, hash
`be91ab9381f07c32d55628f56b1eb46eeec2c47f024242e652f07cb03a51269d`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | ≥0.80 and violations ≤0.05 | **pass**, 1.00 / 0.00 |
| H2 BC fails separation | BC success ≤0.40 and violations ≥0.30 | **pass**, 0.10 / 0.55 |
| H3 DAgger success | ≥0.80 | **pass**, 0.95 |
| H4 DAgger violations | ≤0.05 | **pass**, 0.00 |
| H5 DAgger min separation | ≥8.0 | **pass**, 9.90 |
| H6 DAgger near teacher score | ≥0.90 × teacher | **pass**, 9.9476 vs 10.4491 |
| H7 DAgger over BC | success ≥ BC +0.50 | **pass**, +0.85 |
| H8 replay/hash | exact | **pass** |
| H9 cost | rows/seconds/episodes reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **BC is insufficient for separation.** Only 0.10 task success and 0.55
  violations; most episodes end far from the teacher behavior under closed-loop
  distribution shift.
- **DAgger repairs the behavior.** Round 1 removes violations (min sep 8.37)
  but task success is still 0.25 due slow completion (1,204 steps); round 2
  reaches 0.95 success in 368.8 steps with min separation 9.90.
- **Residual gap to teacher is small but real.** 0.95 vs 1.00 success, score
  9.95 vs 10.45, steps 369 vs 291; not a saturated clone.
- **One central policy controls both drones.** It uses global observations;
  factored/per-drone policies are untested.
- **Task-layer separation only.** No canonical collision physics; no benchmark
  freeze.

## Next

1. Separation-threshold sweep or corridor/formation variant.
2. Robustness of the learned separation policy across lane/separation ranges
   or factored local-observation policies.
3. Canonical collision physics only with a separate RFC/ADR.
4. Do not tune teacher gains, avoid radius, separation_min, observation
   features, hidden size, epochs, episode budgets, seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-crossing-swap.md`](../../tasks/drone-crossing-swap.md)
- Raw results: `results/drone-crossing-swap-bc/` (ignored)
