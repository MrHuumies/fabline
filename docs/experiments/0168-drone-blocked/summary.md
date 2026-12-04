# Experiment 0168 — Blocked-waypoint drone task

- **Status:** complete (positive sensing-dependent task audit; no learned local
  policy; no benchmark freeze)
- **Date:** 2026-12-04
- **Type:** world #2 / sensing-dependent task audit
- **Task:** `world.drone.blocked-waypoint.v1`
- **Code:** `src/fabline/harness/drone_block.py`
- **CLI:** `python -m fabline drone-block`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, ADR 0068, experiments 0165–0167

## Result in one paragraph

**A single large obstacle on the route makes local range sensing necessary.** A
16-ray local potential controller reaches **1.00 success / 10.4665 score /
539.6 steps with zero collisions**; target-only PD, which has no obstacle model,
reaches only **0.05 success / 0.7047 score** and collides on 0.95 of seeds.
Hover and random fail every seed. All six gates pass, including exact replay
hash. There is no learned local policy in this experiment; 0169 adds BC/DAgger,
which saturates. No benchmark freeze.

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

## Pilot (disclosed)

A wall-with-a-gap pilot still let target-only PD through too often (0.65–0.70
success) while local potential reached 0.75–0.95, so it was not a clean
separation. The single blocking obstacle separated cleanly in the pilot
(local 1.00, PD 0.05 on the standard 20 seeds; a 100-seed cross-check gave local
1.00, PD 0.10). The formal block reuses the 20 standard seeds and is a
deterministic task audit, not a generalization estimate.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2000.0 | 66.96 |
| random | 0.0466 | 0.00 | 0.05 | 1989.2 | 60.37 |
| PD (target-only) | 0.7047 | 0.05 | 0.95 | 125.5 | 38.01 |
| **local potential** | **10.4665** | **1.00** | **0.00** | **539.6** | **0.99** |

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 local success | local ≥0.80 | **pass**, 1.00 |
| H2 blind gap | local ≥ PD +0.50 | **pass**, +0.95 |
| H3 blind not trivial | PD ≤0.20 | **pass**, 0.05 |
| H4 local collision | local ≤0.20 | **pass**, 0.00 |
| H5 replay/hash | exact | **pass** |
| H6 cost | seeds/steps/rays reported | **pass**, 20 seeds / 2,000 steps / 16 rays |

`positive = true`; no benchmark freeze.

## Interpretation

- **This is the first sensing-dependent drone task.** Target-only control fails
  because the direct route is blocked; a local range policy succeeds.
- **The obstacle is large and centered on the route.** It is a clean diagnostic,
  not a general obstacle-course benchmark.
- **The local controller is scripted.** 0169 adds BC/DAgger on this layout; it
  already saturates at teacher parity.
- **The layout is task-layer content.** The canonical `DroneState` carries the
  obstacle; the task config and replay metadata carry the layout.
- **Replay is exact.** The action log plus layout config reproduces the state
  hash.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. Learned local policy — BC/DAgger from the local potential teacher is 0169;
   it saturates at 1.00/10.4665.
2. Add a second, harder layout (offset obstacle or wall with a gap) under a new
   pre-registration.
3. Keep the same seed + action + layout replay contract.
4. Do not tune the 0168 obstacle, starts, target, rays, gains, or seeds on test.
5. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-blocked-waypoint.md`](../../tasks/drone-blocked-waypoint.md)
- Raw results: `results/drone-block/` (ignored)
