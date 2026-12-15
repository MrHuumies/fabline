# Experiment 0216 — Canonical collision-swap task audit

- **Status:** complete (positive opt-in canonical collision mechanic + task
  audit; all gates pass; no benchmark freeze)
- **Date:** 2026-12-16
- **Type:** world #2 / opt-in canonical drone–drone collision task audit
- **Task:** `world.drone.collision-swap.v1`
- **Code:** `src/fabline/harness/drone_collision_swap.py`
- **CLI:** `python -m fabline drone-collision-swap`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, RFC 0049, RFC 0050, ADR 0067, ADR 0094,
  experiments 0207–0215

## Result in one paragraph

**Opt-in canonical collision physics turns an uncontrolled head-on pass into a
real failure, and separation-aware PD avoids it.** With
`DroneConfig.drone_collision_radius=1.0`, independent PD collides in **1.00 of
episodes**, leaving task success 0.00 / world success 0.00 / min separation
0.18 / mean steps 124.0. Separation-aware PD reaches **1.00 task success /
0.00 collisions / min separation 9.94 / 291.3 steps**. Hover and random fail
(0.00 success); default collision radius 0.0 leaves existing world behavior
unchanged. All seven gates pass; replay exact; no benchmark freeze.

## Method

- Core opt-in per RFC 0050: `DroneConfig.drone_collision_radius: float = 0.0`;
  when >0, alive drone pairs at center distance ≤ radius collide after
  movement in `DroneWorld.step`, both becoming `alive=False`, velocity 0,
  battery non-negative; canonical state uses existing `DroneBody.alive` (no new
  state field). Default 0.0 is behavior-preserving.
- Task `world.drone.collision-swap.v1`: same seeded crossing-swap geometry as
  0207, no task-layer separation check, canonical collision radius 1.0;
  task success = world success (both alive and at target radius).
- Policies: independent PD, separation-aware PD (avoid radius 60, repulsion
  1.0, side gain 3.0), hover, random.
- Evaluation: seeds 110150–110169; 1,500 max steps; replay separation-aware
  seed 110150.
- No change to frozen factory benchmarks or default drone behavior; no learned
  baseline in this slice.

## Formal results

| Policy | Score | Task success | World success | Collisions | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|
| independent | 0.2259 | 0.00 | 0.00 | 1.00 | 0.18 | 124.0 |
| separation-aware | 10.4491 | **1.00** | 1.00 | 0.00 | 9.94 | 291.3 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 54.75 | 1500.0 |
| random | -0.0221 | 0.00 | 0.00 | 0.00 | 19.82 | 1500.0 |

80 episodes (20 seeds × 4 policies). Replay: seed 110150, 284 actions, hash
`12089513d3b049e4ebdf9c05e0e4b69e54bc5e0be1c0043283d24220203d40df`.
Canonical core tests: negative radius rejected; default 0.0 keeps overlapping
drones alive; radius 2.0 marks overlapping pair dead and done.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 collision active | independent collisions ≥0.80, success ≤0.20 | **pass**, 1.00 / 0.00 |
| H2 separation-aware success | success ≥0.80, collisions ≤0.05 | **pass**, 1.00 / 0.00 |
| H3 separation gap | sep-aware ≥ independent +0.60 | **pass**, +1.00 |
| H4 hover/random fail | both success ≤0.20 | **pass**, 0.00 / 0.00 |
| H5 separation-aware margin | min sep ≥4 × collision radius | **pass**, 9.94 ≥ 4 |
| H6 replay/hash | exact | **pass** |
| H7 cost | seeds/steps/radius/policies reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Canonical collision is now available without changing defaults.** Default
  `drone_collision_radius=0.0` preserves every existing task's behavior and
  hashes; opt-in radius 1.0 makes collision a canonical death/failure.
- **Head-on independent PD always dies.** Collision rate 1.00 with no world
  success; separation-aware PD succeeds 1.00 with min separation 9.94, far
  above the 1.0 collision radius.
- **Existing task-layer result is reinforced canonically.** 0207 measured
  separation task-layer; 0216 shows the same uncontrolled crossing fails in the
  core world when collision is enabled.
- **No learned collision baseline in this slice.** The cross-swap learned
  baselines (0208–0214) already use the same separation-aware teacher; a
  collision-specific learned baseline/robustness slice is open.
- **No benchmark freeze.**

## Next

1. Learned collision-swap baseline or resilience/recovery under collision.
2. Collision-radius sweep or formation/corridor collision variant under
   RFC 0050.
3. Do not tune collision_radius, lane/ranges, gains, avoid radius, seeds, task,
   or world defaults on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-collision-swap.md`](../../tasks/drone-collision-swap.md)
- RFC: [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md)
- Raw results: `results/drone-collision-swap/` (ignored)
