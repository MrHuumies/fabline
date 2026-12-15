# Experiment 0207 — Crossing-swap separation task

- **Status:** complete (positive task-layer separation task audit; all gates
  pass; no benchmark freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / task-layer separation task audit
- **Task:** `world.drone.crossing-swap.v1`
- **Code:** `src/fabline/harness/drone_crossing_swap.py`
- **CLI:** `python -m fabline drone-crossing-swap`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085, experiments 0165–0206

## Result in one paragraph

**A task-layer minimum-separation constraint cleanly separates independent
crossing from separation-aware passing.** On seeds 110150–110169 with
`separation_min=8.0`, the separation-aware policy reaches task success **1.00**
with **0 violations** and min separation **9.94** (mean min separation 11.20),
while independent PD reaches world success 1.00 but **violates separation in
1.00 of episodes** (task success 0.00, min separation 0.005, mean 0.20). Hover
and random fail task and world success. All ten gates pass; replay exact; no
learned baseline; no benchmark freeze.

## Method

- Task-layer contract per RFC 0049: canonical `DroneWorld`/`DroneState` and
  step are unchanged; no obstacles; two drones; seeded head-on lane swap.
- Seeded state: lane `y ~ U(20, 80)`, left x ~ U(10, 25), right x ~
  U(75, 90); drones start at opposite ends and targets are each other's start
  positions; seed parity swaps which drone id starts left.
- Pairwise separation checked every tick including reset; violation if `< 8.0`.
- Task success = both drones reach targets (world success) and no violation.
- Baselines:
  - `independent`: PD (`kp=0.2`, `kd=0.5`) to its own target;
  - `separation_aware`: same PD plus radial repulsion `1.0` and right-hand
    passing side force `3.0` within avoid radius `60.0`;
  - `hover`: zero action;
  - `random`: per-seed uniform random actions.
- Evaluation: 20 seeds; max 1,500 steps; target radius 1.0.
- Replay: separation-aware policy on seed 110150.

## Formal results

| Policy | Score | Task success | World success | Violations | Mean min sep | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent | 10.4492 | 0.00 | 1.00 | 1.00 | 0.20 | 0.005 | 239.3 |
| separation-aware | 10.4491 | **1.00** | 1.00 | 0.00 | 11.20 | 9.94 | 291.3 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 64.50 | 54.75 | 1500.0 |
| random | -0.0221 | 0.00 | 0.00 | 0.00 | 53.33 | 19.82 | 1500.0 |

80 episodes (20 seeds × 4 policies). Replay: seed 110150, 284 actions, hash
`12089513d3b049e4ebdf9c05e0e4b69e54bc5e0be1c0043283d24220203d40df`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 separation-aware task success | ≥0.80 | **pass**, 1.00 |
| H2 separation-aware violation rate | ≤0.05 | **pass**, 0.00 |
| H3 independent violation rate | ≥0.80 | **pass**, 1.00 |
| H4 independent task success | ≤0.20 | **pass**, 0.00 |
| H5 separation gap | separation-aware ≥ independent +0.60 | **pass**, +1.00 |
| H6 hover/random fail | both ≤0.20 | **pass**, 0.00 / 0.00 |
| H7 min separation bound | ≥8.0 | **pass**, 9.94 |
| H8 separation-aware world success | ≥0.80 | **pass**, 1.00 |
| H9 replay/hash | exact | **pass** |
| H10 cost | seeds/steps/separation/policies reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Task-layer separation is a real discriminator.** Independent PD reaches
  both swapped targets with the same world score (~10.45) but passes through
  the other drone every episode; the task-level violation check fails it.
- **Separation-aware passing costs modest time.** Mean steps 291.3 vs 239.3
  (+52 ticks) with task success and min separation preserved.
- **Min separation margin is positive but not huge.** Min 9.94 vs threshold
  8.0; the scripted policy is a baseline, not a robust general formation
  controller.
- **No canonical collision physics or damage.** The world step/state contract
  is unchanged; this is a task-layer constraint per RFC 0049.
- **No learned baseline yet.** The scripted audit is the prerequisite; a
  learned separation baseline is the next slice.
- **One lane, one separation threshold, one pair of policies.** Not a general
  collision/formation benchmark.
- **No benchmark freeze.**

## Next

1. A learned separation baseline (BC/DAgger from the separation-aware policy)
   or a separation-threshold sweep.
2. A corridor/formation variant with two-sided or multi-drone separation.
3. Canonical collision/damage physics only with a separate RFC/ADR.
4. Do not tune separation_min, lane/ranges, controller gains, avoid radius,
   gains, seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-crossing-swap.md`](../../tasks/drone-crossing-swap.md)
- Raw results: `results/drone-crossing-swap/` (ignored)
