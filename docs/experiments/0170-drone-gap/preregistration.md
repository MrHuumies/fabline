# Experiment 0170 — Offset-gap drone task

- **Status:** preregistered
- **Date:** 2026-12-04
- **Type:** world #2 / spatial navigation task audit
- **Task:** `world.drone.gap-waypoint.v1`
- **Code:** `src/fabline/harness/drone_gap.py`
- **CLI:** `python -m fabline drone-gap`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, ADR 0068, ADR 0069, experiments 0168–0169

## Question

Can a vertical wall with an offset gap create a harder sensing-dependent task
than the single blocking obstacle, while still being scripted-solvable and
deterministic?

## Pilot (disclosed)

- Layout: wall at x=50, gap center 40, gap width 12; start x ~ U(35, 45),
  start y ~ U(10, 25), target (82, 50); 16 rays; 2,500 steps.
- Local potential: **10.3715 / 1.00 / 425.6 steps / 0.00 collisions**.
- Target-only PD: **1.6105 / 0.15 / 104.3 steps / 0.85 collisions**.
- Hover: 0.00; random: 0.00 success, 0.85 collision.
- A BC pilot from the local teacher (100 teacher episodes, 2×50 DAgger) also
  saturates: BC 1.00 / 10.3715 / 435.8; DAgger 1.00 / 10.3715 / 423.6;
  teacher 1.00 / 10.3715 / 425.6. It is disclosed but **not promoted** as a
  separate method experiment because it adds no discrimination.

The formal task block reuses the 20 standard seeds and is a deterministic task
audit, not a generalization estimate.

## Method

- 1 drone; 100×100 plane; dt 0.05; max 2,500 steps.
- Vertical wall at x=50 built from overlapping circles; gap center 40, width 12.
- Seeded start: `x ~ U(35, 45)`, `y ~ U(10, 25)`; target fixed at (82, 50).
- Local observation: 12-feature global state + 16 normalized range rays,
  sensor range 20.0.
- Local potential: target attraction (`kp=0.1`, `kd=0.5`) + ray repulsion
  (`repulsion=1.0`).
- Baselines: hover, seeded random, target-only PD, local potential.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: local actions on seed 110150 with the gap layout reproduce the final
  state hash.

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

- All gates pass: valid spatial task; no automatic benchmark freeze.
- H1 fails: local controller is not solvable; revise before learning.
- H2/H3 fail: target-only control is still too strong; the layout is not
  sensing-dependent enough.
- H4 fails: local controller collides too often; report or revise.
- H5 fails: determinism/replay issue; stop and fix.
- H6 fails: reporting issue.
- Do not tune wall position, gap, starts, target, rays, gains, or seeds on test.
- Do not promote the disclosed BC pilot; a harder observation limit or layout is
  the next method question.

## Do not

- Freeze a drone benchmark.
- Claim sim-to-real or general robotics.
- Add a learned experiment in this task audit.
- Add multi-drone coverage in this experiment.
