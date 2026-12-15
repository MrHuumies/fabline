# Experiment 0207 — Crossing-swap separation task

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / task-layer separation task audit
- **Task:** `world.drone.crossing-swap.v1`
- **Code:** `src/fabline/harness/drone_crossing_swap.py`
- **CLI:** `python -m fabline drone-crossing-swap`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085, experiments 0165–0181

## Question

Can a task-layer pairwise minimum-separation constraint distinguish an
independent two-drone crossing swap from a separation-aware scripted policy,
without changing canonical world dynamics? Is the crossing-swap task audit
positive with a clear separation gap and exact replay?

## Pilot (disclosed)

Seeds 110150–110169; `max_steps=1500`, `target_radius=1.0`,
`separation_min=8.0`, `kp=0.2`, `kd=0.5`; separation-aware avoid radius 60,
repulsion 1.0, side gain 3.0. Starts/targets are exact swaps on a seeded
horizontal lane (`y ~ U(20, 80)`, left/right x ranges).

| Policy | Task success | World success | Violations | Mean min sep | Min min sep | Mean steps |
|---|---:|---:|---:|---:|---:|---:|
| independent PD | 0.00 | 1.00 | 1.00 | 0.20 | 0.01 | 239.3 |
| separation-aware PD | 1.00 | 1.00 | 0.00 | 11.20 | 9.94 | 291.3 |
| hover | 0.00 | 0.00 | 0.00 | 54.75 | 54.75 | 1500 |
| random | 0.00 | 0.00 | 0.00 | 19.82 | — | 1500 |

World scores are ~10.45 for both crossing policies; task success is the
discriminator. Independent min separation is 0.01–0.41.

## Method

- Task-layer contract per RFC 0049: canonical `DroneWorld`/`DroneState`
  unchanged; no obstacles; two drones; seeded lane swap; separation checked at
  every tick including reset; task success = world success and no violation.
- Baselines:
  - `independent`: PD (`kp=0.2`, `kd=0.5`) to its own target;
  - `separation_aware`: same PD plus radial repulsion and right-hand passing
    side force within avoid radius 60 (`repulsion=1.0`, `side_gain=3.0`);
  - `hover`: zero action;
  - `random`: per-seed uniform random actions in `[-1, 1]`.
- Evaluation: 20 seeds; report task success, world success, violation rate,
  mean/min minimum separation, score, steps, final distance.
- Replay: separation-aware policy on seed 110150; deterministic action replay
  must reproduce the state hash.
- No learned baseline in this slice.

## Gates

| Gate | Threshold |
|---|---|
| H1 separation-aware success | ≥0.80 |
| H2 separation-aware violation rate | ≤0.05 |
| H3 independent violation rate | ≥0.80 |
| H4 independent task success | ≤0.20 |
| H5 separation gap | separation-aware ≥ independent +0.60 |
| H6 hover and random fail | both task success ≤0.20 |
| H7 minimum separation bound | separation-aware min min sep ≥8.0 |
| H8 separation-aware world success | ≥0.80 |
| H9 replay/hash | exact |
| H10 cost | seeds/steps/separation/policies reported |

## Freeze rule

- All gates pass: valid task-layer separation diagnostic; no benchmark freeze.
- H1/H2/H7/H8 fail: separation-aware scripted baseline does not solve the
  task; stop and report, do not add a learned baseline.
- H3–H6 fail: task does not discriminate independent/hover/random; report and
  do not freeze.
- H9–H10 fail: determinism/reporting issue; fix before interpreting.
- Do not tune separation_min, lane/ranges, controller gains, avoid radius, or
  gains on test; do not change canonical collision physics in this experiment.

## Do not

- Add learned policies, collision damage, formation formations, or benchmarks.
- Freeze a drone benchmark.
- Change the canonical drone step or state contract here.
- Mix drone and factory scores.
