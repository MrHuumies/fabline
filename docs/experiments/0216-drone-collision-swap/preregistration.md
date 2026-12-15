# Experiment 0216 — Canonical collision-swap task audit

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / opt-in canonical drone–drone collision task audit
- **Task:** `world.drone.collision-swap.v1`
- **Code:** `src/fabline/harness/drone_collision_swap.py`
- **CLI:** `python -m fabline drone-collision-swap`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, RFC 0049, RFC 0050, ADR 0067, ADR 0094,
  experiments 0207–0215

## Question

Does opt-in canonical drone–drone collision physics act as a real task
failure, and does the existing separation-aware scripted policy avoid it?
Independent head-on PD should collide and die; separation-aware PD should pass;
hover/random should fail; replay should match.

## Pilot (disclosed)

Seeds 110150–110169; default crossing geometry; `collision_radius=1.0`,
`max_steps=1500`; `DroneConfig.drone_collision_radius=1.0`; same policies as
0207 (independent PD, separation-aware PD avoid radius 60 / repulsion 1 / side
gain 3; hover; random).

| Policy | Task success | World success | Collisions | Min min sep | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|
| independent | 0.00 | 0.00 | 1.00 | 0.18 | 124.0 | 0.23 |
| separation-aware | 1.00 | 1.00 | 0.00 | 9.94 | 291.3 | 10.45 |
| hover | 0.00 | 0.00 | 0.00 | 54.75 | 1500.0 | 0.00 |
| random | 0.00 | 0.00 | 0.00 | 19.82 | 1500.0 | -0.02 |

Canonical core unit behavior pilot: default radius 0.0 keeps overlapping
drones alive; radius 2.0 marks two overlapping drones dead and done.

## Method

- Add `DroneConfig.drone_collision_radius=0.0` (opt-in) per RFC 0050; when
  enabled, alive pair distance ≤ radius marks both dead (`alive=False`,
  zero velocity) in `DroneWorld.step` before success/done.
- Task `world.drone.collision-swap.v1`: same seeded crossing-swap state as
  0207; canonical collision radius 1.0; no task-layer separation check;
  task success = world success (requires both alive and at targets).
- Policies: independent PD, separation-aware PD, hover, random.
- Evaluation: 20 seeds 110150–110169; collision rate = any drone dead;
  report min separation; replay separation-aware seed 110150.
- No benchmark freeze; no learned baseline in this slice.

## Gates

| Gate | Threshold |
|---|---|
| H1 collision active | independent collision rate ≥0.80 and task success ≤0.20 |
| H2 separation-aware success | task success ≥0.80 and collisions ≤0.05 |
| H3 separation gap | separation-aware ≥ independent +0.60 |
| H4 hover/random fail | both task success ≤0.20 |
| H5 separation-aware margin | min min separation ≥4 × collision_radius (4.0) |
| H6 replay/hash | exact |
| H7 cost | seeds/steps/radius/policies reported |

## Freeze rule

- All gates pass: canonical opt-in collision mechanic + task audit valid; no
  benchmark freeze.
- H1 fail: collision mechanic does not trigger; fix/test core before task.
- H2–H5 fail: separation-aware baseline or task geometry invalid; report
  honestly, do not tune on eval seeds.
- H6–H7 fail: determinism/reporting issue; fix before interpreting.
- Do not tune collision_radius, lane/ranges, gains, avoid radius, seeds, task,
  or world defaults on test; do not freeze a benchmark.

## Do not

- Change default-config behavior for existing tasks.
- Add learned baselines or benchmark freeze here.
- Mix drone and factory scores.
