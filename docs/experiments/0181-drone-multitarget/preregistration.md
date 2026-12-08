# Experiment 0181 — Two-drone, two-target search

- **Status:** preregistered
- **Date:** 2026-12-08
- **Type:** world #2 / multi-agent partial-observation task audit
- **Task:** `world.drone.multitarget-search.v1`
- **Code:** `src/fabline/harness/drone_multitarget.py`
- **CLI:** `python -m fabline drone-multitarget`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, ADR 0074, experiments 0172–0173

## Question

Can two drones search for two hidden targets through the shared offset gap and
both reach their targets, while a scripted multi-drone sweep stays solvable?

## Pilot (disclosed)

- Two drones; targets at `(82, 30)` and `(82, 70)`; both hidden beyond 30.
- Multi-drone sweep: **10.3881 / 1.00 / 594.0 steps / 0.00 collisions**.
- Hover: 0.00; random: 0.00 with 0.85 collision; privileged PD: 0.00 with 1.00
  collision.
- All targets hidden at reset: **20/20** episodes.
- The formal task block reuses the 20 standard seeds and is a deterministic task
  audit, not a generalization estimate.

## Method

- Two drones; 100×100 plane; dt 0.05; max 2,500 steps.
- Offset-gap wall (x=50, gap center 40, width 12).
- Drone starts: `x ~ U(35, 45)`, `y ~ U(10, 25)` independently; targets fixed
  at `(82, 30)` and `(82, 70)`.
- Target offsets hidden when range >30; 16 rays per drone.
- Scripted policy: independent per-drone virtual pass, wall gap, and vertical
  sweep; switch to the target when visible.
- Success requires both drones within their targets.
- Baselines: hover, seeded random, privileged PD, multi-drone sweep.
- Replay: sweep actions on seed 110150 reproduce the joint state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 sweep success | sweep ≥0.80 |
| H2 sweep gap | sweep ≥ random +0.50 |
| H3 random not trivial | random ≤0.20 |
| H4 all targets hidden at reset | 100% of episodes |
| H5 replay/hash | exact |
| H6 cost | seeds/steps/rays reported |

## Freeze rule

- All gates pass: valid multi-agent search task; no automatic benchmark freeze.
- H1 fails: sweep policy is not solvable; revise before learning.
- H2/H3 fail: random is too strong or the task is not discriminative.
- H4 fails: target visible at reset; adjust layout/beacon.
- H5 fails: determinism/replay issue; stop and fix.
- H6 fails: reporting issue.
- Do not tune target positions, starts, wall/gap, beacon, rays, gains, or seeds
  on test.

## Do not

- Freeze a drone benchmark.
- Claim coordination/communication from independent per-drone sweeps.
- Add a learned experiment in this task audit.
- Add communication or multi-drone collision mechanics in this experiment.
