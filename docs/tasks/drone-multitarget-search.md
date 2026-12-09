# Task card — drone two-target search

- **Task ID:** `world.drone.multitarget-search.v1`
- **Version:** 0.1.0
- **Status:** multi-agent task audit positive (0181); joint BC 0.50 → DAgger
  1.00 (0182); no benchmark freeze
- **World:** `drone` world #2 (2D point-mass)
- **Owner:** FABLINE
- **Date:** 2026-12-08
- **RFC:** [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md),
  [`0074-drone-multitarget-search.md`](../decisions/0074-drone-multitarget-search.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

Two drones must each find their own target through the shared offset gap. Target
offsets are hidden beyond a 30-unit beacon, so each drone must search before it
can home. Success requires both drones at their targets.

## Contract

- 2 drones; 100×100 plane; dt 0.05; max 2,500 steps.
- Offset-gap wall: x=50, gap center 40, width 12.
- Starts: each drone `x ~ U(35, 45)`, `y ~ U(10, 25)`.
- Targets: `(82, 30)` and `(82, 70)`; hidden when range >30.
- 16 rays per drone; no drone-drone collision, assignment, or communication.
- Action: per-drone continuous thrust in `[-1, 1]^2`, clipped.
- Success: both live drones within their target radii.
- Seeds: 110150–110169; one episode per seed.
- Layout and beacon: task-layer content; `DroneState` carries both drones and
  targets.

## Baselines

| Baseline | Rule |
|---|---|
| hover | zero thrust |
| random | seeded uniform thrust, per drone |
| pd_privileged | global target feedback, per drone |
| multi_sweep | independent per-drone search/sweep |

## Results — 0181

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 55.47 |
| random | -0.0235 | 0.00 | 0.85 | 1683.9 | 58.80 |
| PD (privileged) | 0.1284 | 0.00 | 1.00 | 913.0 | 37.32 |
| **multi-drone sweep** | **10.3881** | **1.00** | **0.00** | **594.0** | **0.59** |

Targets hidden at reset: **20/20** episodes.

## Gates

| Gate | Threshold | 0181 |
|---|---|---|
| H1 sweep success | sweep ≥0.80 | pass, 1.00 |
| H2 sweep gap | sweep ≥ random +0.50 | pass, +1.00 |
| H3 random not trivial | random ≤0.20 | pass, 0.00 |
| H4 all targets hidden at reset | 100% | pass, 1.00 |
| H5 replay/hash | exact | pass |
| H6 cost | seeds/steps/rays reported | pass |

## Learned baseline (0182)

A centralized joint MLP on the 52-feature observation reaches **0.50** BC
success / 5.2925 / 1544.5; two DAgger rounds ×50 recover **1.00 / 10.3879 /
594.1**, matching the teacher. This is a centralized joint policy, not
communication or assignment. See
[`experiments/0182-drone-multitarget-bc`](../experiments/0182-drone-multitarget-bc/summary.md).

## Known pitfalls

- **Independent per-drone sweep is not coordination.** No communication,
  assignment, or shared policy.
- **No drone-drone collision.** Drones can overlap.
- **Two fixed targets and two drones.** This is not a general multi-agent
  benchmark.
- **The learned baseline is centralized.** It sees both drones and outputs both
  actions; it is not communication, assignment, or decentralized control.
- Not a benchmark; do not mix with factory scores.
- Do not tune target positions, starts, wall/gap, beacon, rays, gains, or seeds
  on test.

## Next

1. A shared report/communication task is 0183: report 1.00 vs no-report 0.00,
   one message.
2. Or drone-drone collision/formation mechanics.
3. Do not tune the joint MLP, DAgger budget, or task on test.

## Version

`world.drone.multitarget-search.v1` / 0.1.0. Not a frozen benchmark.
