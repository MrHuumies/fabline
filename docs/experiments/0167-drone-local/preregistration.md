# Experiment 0167 — Local range/bearing drone waypoint

- **Status:** preregistered
- **Date:** 2026-12-04
- **Type:** world #2 / partial-observation task audit
- **Task:** `world.drone.local-waypoint.v1`
- **Code:** `src/fabline/harness/drone_local.py`
- **CLI:** `python -m fabline drone-local`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, experiments 0165/0166

## Question

Does a 16-ray local range sensor plus circular obstacles create a valid,
scripted-solvable partial-observation task with a measurable gap to the
global-obstacle oracle, before adding a learned local policy?

## Pilot (disclosed)

- 20 seeds, 2,000 steps, 6 obstacles radius 3, clearance 8, sensor range 20,
  16 rays.
- Local potential 7.30 / 0.70; global potential 7.79 / 0.75; PD 8.78 / 0.85;
  hover/random 0.0.
- The local controller is within 0.05 success of the global-obstacle oracle.
  PD has no obstacle model and remains a privileged target-only baseline.

## Method

- 1 drone; 100×100; dt 0.05; max 2,000 steps; 6 circular obstacles.
- Local observation: 12-feature global state + 16 normalized range rays.
- Local potential controller: target attraction + ray repulsion.
- Global potential: same controller with obstacle centers (oracle).
- Baselines: hover, random, PD, local potential, global potential.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: local potential actions on seed 110150 reproduce the state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 local success | local potential ≥0.60 |
| H2 local gap | local potential ≥ random +0.50 |
| H3 random not trivial | random ≤0.20 |
| H4 near global oracle | local ≥ global −0.10 success |
| H5 global oracle | global potential ≥0.60 |
| H6 replay/hash | exact |
| H7 cost | seeds/steps/rays reported |

## Freeze rule

- All gates pass: valid partial-view task; no automatic benchmark freeze.
- H1/H2 fail: local baselines are not solvable; revise before learning.
- H4 fails: local sensing is far below the global oracle; report.
- H3 fails: random is too strong.
- H6 fails: determinism/replay issue; stop and fix.
- H5/H7 fail: contract/reporting issue.
- Do not tune rays, range, obstacles, gains, or seeds on test.

## Do not

- Freeze a drone benchmark.
- Claim sim-to-real or general robotics.
- Add multi-drone coverage in this experiment.
