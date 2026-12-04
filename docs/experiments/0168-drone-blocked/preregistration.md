# Experiment 0168 — Blocked-waypoint drone task

- **Status:** preregistered
- **Date:** 2026-12-04
- **Type:** world #2 / sensing-dependent task audit
- **Task:** `world.drone.blocked-waypoint.v1`
- **Code:** `src/fabline/harness/drone_block.py`
- **CLI:** `python -m fabline drone-block`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, ADR 0068, experiments 0165–0167

## Question

Does a single large obstacle placed between the start and target make local
range sensing necessary, while keeping a scripted local controller solvable and
deterministic?

## Pilot (disclosed)

- A wall-with-a-gap pilot still let target-only PD through too often (0.65–0.70
  success); local potential reached 0.75–0.95. Not a clean separation.
- A single blocking obstacle at (50, 50), radius 10, with seeded starts on the
  left and a fixed target on the right separates cleanly:
  - local 16-ray potential, repulsion 4.0: **10.4665 / 1.00 / 539.6 steps /
    0.00 collisions**;
  - target-only PD: **0.7047 / 0.05 / 125.5 steps / 0.95 collisions**;
  - hover/random: 0.00 success.
- A 100-seed cross-check gave local 1.00 and PD 0.10. The formal block reuses
  the 20 standard seeds and is a deterministic task audit, not a generalization
  estimate.

## Method

- 1 drone; 100×100 plane; dt 0.05; max 2,000 steps.
- One circular obstacle at (50, 50), radius 10.
- Seeded start: `x ~ U(8, 28)`, `y ~ U(15, 85)`; target fixed at (82, 50).
- Local observation: 12-feature global state + 16 normalized range rays,
  sensor range 20.0.
- Local potential: target attraction (`kp=0.1`, `kd=0.5`) + ray repulsion
  (`repulsion=4.0`).
- Baselines: hover, seeded random, target-only PD, local potential.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: local actions on seed 110150 with the same layout config reproduce
  the final state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 local success | local ≥0.80 |
| H2 blind gap | local ≥ PD +0.50 |
| H3 blind not trivial | PD ≤0.20 |
| H4 local collision | local collisions ≤0.20 |
| H5 replay/hash | exact |
| H6 cost | seeds/steps/rays reported |

## Freeze rule

- All gates pass: valid sensing-dependent task; no automatic benchmark freeze.
- H1 fails: local controller is not solvable; revise before learning.
- H2/H3 fail: target-only control is still too strong; the layout is not
  sensing-dependent.
- H4 fails: local controller collides too often; report or revise.
- H5 fails: determinism/replay issue; stop and fix.
- H6 fails: reporting issue.
- Do not tune obstacle radius/position, starts, target, rays, gains, or seeds on
  test.

## Do not

- Freeze a drone benchmark.
- Claim sim-to-real or general robotics.
- Add a learned local policy in this experiment.
- Add multi-drone coverage in this experiment.
