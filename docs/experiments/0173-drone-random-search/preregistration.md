# Experiment 0173 — Randomized-target search task

- **Status:** preregistered
- **Date:** 2026-12-05
- **Type:** world #2 / partial-observation search task audit
- **Task:** `world.drone.random-search.v1`
- **Code:** `src/fabline/harness/drone_random_search.py`
- **CLI:** `python -m fabline drone-random-search`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0070, ADR 0071, experiments 0172

## Question

Does randomizing the target's vertical position turn the fixed-target search
task into a real search problem while keeping a scripted, observation-limited
sweep policy solvable?

## Pilot (disclosed)

- Target y ~ U(20, 80), hidden beyond a 30-unit beacon; target x=82.
- Sweep policy: **10.3918 / 1.00 / 483.8 steps / 0.00 collisions**.
- Privileged PD: 0.5805 / 0.05; random 0.00; hover 0.00.
- Target hidden at reset: **20/20** seeds.
- The formal task block reuses the 20 standard seeds and is a deterministic task
  audit, not a generalization estimate.

## Method

- Offset-gap wall; target x=82, target y ~ U(20,80); target range hidden >30.
- Search policy: virtual target `(100,40)` until past the wall, then `(72,40)`,
  then a vertical sweep between y=15 and y=85; switch to target when visible.
- Baselines: hover, seeded random, privileged PD, sweep search.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: sweep actions on seed 110150 with the random-target layout reproduce
  the final state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 sweep success | sweep ≥0.80 |
| H2 sweep gap | sweep ≥ random +0.50 |
| H3 random not trivial | random ≤0.20 |
| H4 target hidden at reset | 100% of seeds |
| H5 replay/hash | exact |
| H6 cost | seeds/steps/rays reported |

## Freeze rule

- All gates pass: valid randomized search task; no automatic benchmark freeze.
- H1 fails: sweep policy is not solvable; revise before learning.
- H2/H3 fail: random is too strong or the task is not discriminative.
- H4 fails: target visible at reset; adjust distance/beacon.
- H5 fails: determinism/replay issue; stop and fix.
- H6 fails: reporting issue.
- Do not tune target range, beacon, sweep path, wall/gap, rays, gains, or seeds
  on test.

## Do not

- Freeze a drone benchmark.
- Claim sim-to-real or general robotics.
- Add a learned experiment in this task audit.
- Add multi-drone coverage in this experiment.
