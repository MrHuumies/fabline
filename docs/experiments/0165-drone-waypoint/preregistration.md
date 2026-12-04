# Experiment 0165 — Global drone waypoint task

- **Status:** preregistered
- **Date:** 2026-12-04
- **Type:** world #2 / continuous control task audit
- **Task:** `world.drone.waypoint.v1`
- **Code:** `src/fabline/harness/drone_waypoint.py`
- **CLI:** `python -m fabline drone-waypoint`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, world card `docs/worlds/drone.md`

## Question

Does the global-observation waypoint task give a clean scripted/random separation
with deterministic replay, before adding obstacles, sensors, or multi-agent
coverage?

## Method

- 2D drone world; 1 drone; 100×100; dt 0.05; max 1,000 steps.
- Seeds 110150–110169; one episode per seed.
- Continuous thrust `[-1, 1]^2`; target radius 1.0; no obstacles; no wind.
- Baselines: hover (zero thrust), seeded random, PD (`kp=0.1`, `kd=0.5`).
- Replay: record PD seed 110150 actions and compare final state hashes.

## Gates

| Gate | Threshold |
|---|---|
| H1 scripted success | PD success ≥0.60 |
| H2 scripted gap | PD success ≥ random +0.50 |
| H3 random not trivial | random success ≤0.20 |
| H4 replay/hash | replay final hash equals original |
| H5 cost | seeds/steps reported |

## Freeze rule

- All gates pass: valid first task; no automatic benchmark freeze.
- H1/H2 fail: task not solvable or not discriminative; revise before learning.
- H3 fails: random is too strong; revise targets/dynamics.
- H4 fails: determinism/replay issue; stop and fix.
- H5 fails: reporting issue.
- Do not tune gains, seeds, or thresholds on test after the formal block.

## Do not

- Add a learned policy, obstacles, sensors, or multi-agent coverage in this
  experiment.
- Freeze a drone benchmark.
