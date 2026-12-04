# Experiment 0165 — Global drone waypoint task

- **Status:** complete (positive task audit; no learned policy; no benchmark
  freeze)
- **Date:** 2026-12-04
- **Type:** world #2 / continuous control task audit
- **Task:** `world.drone.waypoint.v1`
- **Code:** `src/fabline/harness/drone_waypoint.py`
- **CLI:** `python -m fabline drone-waypoint`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, world card `docs/worlds/drone.md`

## Result in one paragraph

**The global waypoint task cleanly separates scripted control from hover and
random.** PD reaches **1.00 success / 10.3105 score / 364.6 steps**; hover and
random both fail every episode (0.00 success; random score -0.0666). H1–H5 pass,
including exact replay hash. There is no learned policy yet and no benchmark
freeze.

## Method

- 2D drone world; 1 drone; 100×100; dt 0.05; max 1,000 steps.
- Seeds 110150–110169; one episode per seed.
- Continuous thrust `[-1, 1]^2`; target radius 1.0; no obstacles; no wind.
- Policies: hover (zero thrust), seeded random, PD (`kp=0.1`, `kd=0.5`).
- Replay: record PD actions on seed 110150 and compare final state hashes.

## Formal results

| Policy | Score | Success | Steps | Final distance |
|---|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 1000.0 | 44.90 |
| random | -0.0666 | 0.00 | 1000.0 | 54.33 |
| **PD** | **10.3105** | **1.00** | **364.6** | **1.00** |

## Gates

| Gate | Result |
|---|---|
| H1 scripted success | **pass**, 1.00 |
| H2 scripted gap | **pass**, +1.00 over random |
| H3 random not trivial | **pass**, 0.00 |
| H4 replay/hash | **pass** |
| H5 cost | **pass**, 20 seeds / 1,000 steps |

`positive = true`; no benchmark freeze.

## Interpretation

- **The task is valid and discriminative for scripted control.** PD succeeds
  every seed; hover/random fail.
- **PD is a scripted ceiling, not a learned baseline.** It uses target offsets
  and velocity; a learned policy is next.
- **No obstacles or wind.** This is the simplest waypoint task; robustness and
  local sensors are later phases.
- **Replay is exact.** The `DroneReplay` action log reproduces the state hash.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. Add a learned waypoint baseline (BC/MLP/PPO) under a new pre-registration.
2. Add local range sensors/obstacles before multi-agent coverage.
3. Do not tune PD gains or seeds on test.
4. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/drone-waypoint/` (ignored)
