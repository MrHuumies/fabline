# Experiment 0172 — Target-search drone task

- **Status:** preregistered
- **Date:** 2026-12-04
- **Type:** world #2 / partial-observation task audit
- **Task:** `world.drone.target-search.v1`
- **Code:** `src/fabline/harness/drone_search.py`
- **CLI:** `python -m fabline drone-search`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0069, ADR 0070, experiments 0170–0171

## Question

Does hiding the target offset outside a limited beacon range create a valid
partial-observation task that a local search policy can solve without a global
target offset?

## Pilot (disclosed)

- Layout: offset-gap wall (0170); target sensor range 30; search toward
  `(100, 50)` until the target is visible.
- Search potential: **10.3715 / 1.00 / 414.1 steps / 0.00 collisions**.
- Target-only PD (privileged global target): 1.6105 / 0.15; random 0.00;
  hover 0.00.
- Target is hidden at reset on **20/20** seeds.
- BC pilot: 100 teacher episodes saturate at 1.00 / 10.3715 / 520.2; a 5-episode
  pilot is 0.70 / 7.3315 and two DAgger rounds ×5 recover 1.00 / 10.3715. The
  pilot is disclosed but **not promoted** as a separate method experiment; the
  task audit is the formal block.

The formal task block reuses the 20 standard seeds and is a deterministic task
audit, not a generalization estimate.

## Method

- Task: offset-gap wall; target offset zeroed when range >30; 16 rays; 2,500
  steps.
- Search policy: target attraction when visible, otherwise attraction toward
  `(100, 50)`; ray repulsion strength 4.0.
- Baselines: hover, seeded random, privileged PD with global target,
  observation-limited search policy.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: search actions on seed 110150 with the target-search layout reproduce
  the final state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 search success | search ≥0.80 |
| H2 search gap | search ≥ random +0.50 |
| H3 random not trivial | random ≤0.20 |
| H4 target hidden at reset | 100% of seeds |
| H5 replay/hash | exact |
| H6 cost | seeds/steps/rays reported |

## Freeze rule

- All gates pass: valid target-search task; no automatic benchmark freeze.
- H1 fails: search policy is not solvable; revise before learning.
- H2/H3 fail: random is too strong or the task is not discriminative.
- H4 fails: the target is visible at reset; increase layout distance or reduce
  beacon range.
- H5 fails: determinism/replay issue; stop and fix.
- H6 fails: reporting issue.
- Do not tune beacon range, virtual target, wall/gap, rays, gains, or seeds on
  test.
- Do not promote the BC pilot; a separate method experiment is needed.

## Do not

- Freeze a drone benchmark.
- Claim sim-to-real or general robotics.
- Add a learned experiment in this task audit.
- Add multi-drone coverage in this experiment.
