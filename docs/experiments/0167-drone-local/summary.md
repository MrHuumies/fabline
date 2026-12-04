# Experiment 0167 — Local range/bearing drone waypoint

- **Status:** complete (positive task audit by its pre-registered gates; **not
  yet a sensing discriminator**; no learned local policy; no benchmark freeze)
- **Date:** 2026-12-04
- **Type:** world #2 / partial-observability task audit
- **Task:** `world.drone.local-waypoint.v1`
- **Code:** `src/fabline/harness/drone_local.py`
- **CLI:** `python -m fabline drone-local`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, experiments 0165/0166

## Result in one paragraph

**The local-sensing task passes all seven pre-registered gates, but it does not
yet establish that local sensing is necessary.** A 16-ray local potential
controller reaches **0.70 success / 7.2991 score / 771.4 steps**, within 0.05
success of the obstacle-aware global-potential oracle **0.75 / 7.7867 / 504.3
steps**; hover and random fail every seed, and replay is exact. However,
target-only PD remains stronger at **0.85 success / 8.7841 score**, so the
sparse obstacles do not force obstacle-aware control. There is no learned local
policy and no benchmark freeze.

## Method

- 1 drone; 100×100 plane; dt 0.05; max 2,000 steps.
- 6 circular obstacles, radius 3.0, clearance 8.0 from drone/target spawns.
- Local observation: 12-feature global state + 16 normalized range rays,
  sensor range 20.0.
- Local potential controller: target attraction plus ray repulsion.
- Global potential: same controller with obstacle centers (obstacle-aware
  oracle).
- Baselines: hover, random, PD, local potential, global potential.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: local-potential actions on seed 110150 reproduce the final state hash.

## Pilot (disclosed)

The pilot used the same six-obstacle configuration and produced local potential
7.30 / 0.70, global potential 7.79 / 0.75, PD 8.78 / 0.85. The formal block
reproduced those deterministic values.

## Formal results

| Policy | Score | Success | Steps | Final distance |
|---|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 2000.0 | 44.90 |
| random | -0.0704 | 0.00 | 1784.3 | 54.86 |
| PD (target-only) | **8.7841** | **0.85** | 321.6 | 4.72 |
| local potential | 7.2991 | 0.70 | 771.4 | 2.61 |
| global potential | 7.7867 | 0.75 | 504.3 | 4.36 |

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 local success | local ≥0.60 | **pass**, 0.70 |
| H2 local gap | local ≥ random +0.50 | **pass**, +0.70 |
| H3 random not trivial | random ≤0.20 | **pass**, 0.00 |
| H4 near global oracle | local ≥ global −0.10 | **pass**, 0.70 ≥ 0.65 |
| H5 global oracle | global ≥0.60 | **pass**, 0.75 |
| H6 replay/hash | exact | **pass** |
| H7 cost | seeds/steps/rays reported | **pass**, 20 seeds / 2,000 steps / 16 rays |

`positive = true`; no benchmark freeze.

## Interpretation

- **The local sensor task is valid and deterministic.** A 16-ray controller
  solves 0.70 of seeds and is close to its obstacle-aware oracle.
- **Partial observability is not yet a discriminator.** PD uses only target
  offsets and velocity, ignores obstacles, and still reaches 0.85. The local
  task is a scaffold, not evidence that sensing is required.
- **Obstacle avoidance currently hurts.** Adding repulsion to the same target
  controller lowers success versus PD; the open layout rarely blocks the direct
  path.
- **The learned waypoint baseline is not extended here.** No learned local
  policy is trained; the next task should first make obstacle layout matter.
- **Replay is exact.** The local controller is deterministic.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. Add a sensing-dependent layout (corridor, wall with a gap, or blocked direct
   path) under a new pre-registration.
2. Add a learned local policy only after that layout separates target-only
   control from obstacle-aware control.
3. Keep the same seed + action + config replay contract.
4. Do not tune the 0167 obstacles, rays, gains, or seeds on test.
5. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-local-waypoint.md`](../../tasks/drone-local-waypoint.md)
- Raw results: `results/drone-local/` (ignored)
