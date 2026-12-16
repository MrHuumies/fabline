# Task card — drone randomized-target search

- **Task ID:** `world.drone.random-search.v1`
- **Version:** 0.1.0
- **Status:** partial-observation search task positive (0173); BC 0.05 → DAgger
  1.00 (0174); 4-frame BC 0.50, frame-stack DAgger 1.00 (0175); GRU BC 0.70,
  GRU DAgger 1.00 (0176); wind shift nominal BC 0.15 → wind DAgger 1.00 (0177);
  multi-wind held-out x-axis BC 0.925, DAgger 1.00 (0178); multi-direction BC
  0.60 x-axis / 0.475 diagonal, DAgger 1.00 both (0179); true online GRU
  negative at matched budget (0180); selected for draft `drone-v0.1` scope
  (RFC 0051/ADR 0098); no benchmark freeze
- **World:** `drone` world #2 (2D point-mass)
- **Owner:** FABLINE
- **Date:** 2026-12-05
- **RFC:** [`0046-drone-world.md`](../rfcs/0046-drone-world.md)
- **ADR:** [`0098-drone-benchmark-scope.md`](../decisions/0098-drone-benchmark-scope.md),
  [`0070-drone-target-search.md`](../decisions/0070-drone-target-search.md),
  [`0071-drone-random-search.md`](../decisions/0071-drone-random-search.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

A drone must pass through an offset gap and find a target whose vertical
position is randomized. The target offset is hidden until the drone is within a
limited beacon range, so the policy must sweep the right-side region.

## Contract

- 1 drone; 100×100 plane; dt 0.05; max 2,500 steps.
- Offset-gap wall: x=50, gap center 40, width 12.
- Seeded start: `x ~ U(35, 45)`, `y ~ U(10, 25)`.
- Target: `x=82`, `y ~ U(20, 80)`; hidden when range >30.
- Local observation: 28 features; target offsets zero while hidden.
- Action: continuous thrust in `[-1, 1]^2`, clipped.
- Search policy: virtual target `(100,40)` until past the wall, then `(72,40)`,
  then vertical sweep 15–85; switch to target when visible.
- Success: within target radius before max steps.
- Seeds: 110150–110169; one episode per seed.
- Layout and beacon: task-layer content; `DroneState` carries the target.

## Baselines

| Baseline | Rule |
|---|---|
| hover | zero thrust |
| random | seeded uniform thrust |
| pd_privileged | global target feedback (privileged) |
| sweep | observation-limited search + sweep |

## Results — 0173

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 56.40 |
| random | 0.0047 | 0.00 | 0.85 | 1290.5 | 55.74 |
| PD (privileged) | 0.5805 | 0.05 | 0.95 | 71.8 | 45.01 |
| **sweep** | **10.3918** | **1.00** | **0.00** | **483.8** | **1.00** |

Target hidden at reset: **20/20** seeds.

## Gates

| Gate | Threshold | 0173 |
|---|---|---|
| H1 sweep success | sweep ≥0.80 | pass, 1.00 |
| H2 sweep gap | sweep ≥ random +0.50 | pass, +1.00 |
| H3 random not trivial | random ≤0.20 | pass, 0.00 |
| H4 target hidden at reset | 100% | pass, 1.00 |
| H5 replay/hash | exact | pass |
| H6 cost | seeds/steps/rays reported | pass |

## Learned baseline (0174)

| Policy | Score | Success | Collision | Steps |
|---|---:|---:|---:|---:|
| teacher sweep | 10.3918 | 1.00 | 0.00 | 483.8 |
| BC | 0.5406 | 0.05 | 0.00 | 2398.3 |
| **DAgger (2×50)** | **10.3918** | **1.00** | **0.00** | **480.5** |

BC fails to find the target; two DAgger rounds ×50 recover teacher parity. The
observation has no explicit sweep-direction flag, but position and velocity carry
enough signal; this is a distribution-shift result, not proof that recurrence is
required. See
[`experiments/0174-drone-random-search-bc`](../experiments/0174-drone-random-search-bc/summary.md).

A 4-frame stack (0175) raises BC to **0.50** success but still collides on 0.25
of seeds; frame-stack DAgger reaches **1.00 / 10.3918 / 495.8**. History helps,
but does not replace on-policy correction. See
[`experiments/0175-drone-random-search-frame-bc`](../experiments/0175-drone-random-search-frame-bc/summary.md).

A fixed-window GRU (0176) reaches **0.70** BC with only 20 teacher episodes and
**1.00** DAgger with one round ×10; a matched-budget frame-stack gives BC 0.15,
DAgger 0.95. The GRU is a 12-step fixed-window model, not a full-episode
hidden-state policy. See
[`experiments/0176-drone-random-search-gru-bc`](../experiments/0176-drone-random-search-gru-bc/summary.md).

## Wind robustness (0177)

A constant wind `(0.4, 0)` is an OOD condition on the same task. A wind-aware
teacher reaches 1.00; the uncompensated sweep falls to 0.30; nominal GRU BC
reaches only 0.15. Wind-trained GRU BC reaches 0.85, and two wind DAgger rounds
×20 recover 1.00 / 10.3918 / 533.0. This is one wind vector on one layout, not a
general robustness claim. See
[`experiments/0177-drone-wind-search`](../experiments/0177-drone-wind-search/summary.md).

## Multi-wind generalization (0178)

Training on ±0.2/±0.4/±0.6 x-axis winds gives **0.925** held-out x-axis success
(0.5 and -0.5) vs **0.00** for a single-wind GRU BC; multi-wind DAgger reaches
1.00. The diagonal `(0.3, 0.3)` direction is a reported challenge: multi BC 0.15,
multi DAgger 0.50. It is not gated or promoted. See
[`experiments/0178-drone-multiwind-search`](../experiments/0178-drone-multiwind-search/summary.md).

## Multi-direction training (0179)

Adding diagonal training winds improves diagonal BC to 0.475 but regresses
held-out x-axis BC to 0.60 (from 0.925 in 0178). Multi-direction DAgger reaches
1.00 on both held-out x-axis and diagonal winds. The BC result is mixed, not a
win. See
[`experiments/0179-drone-multidirection-search`](../experiments/0179-drone-multidirection-search/summary.md).

## True online GRU (0180)

A persistent hidden-state GRU trained on full episodes is **negative** at the
matched budget: BC 0.00, DAgger 0.45, versus fixed-window GRU BC 0.70 and
DAgger 1.00. The line is closed at this representation/budget; do not tune it.
See
[`experiments/0180-drone-online-gru`](../experiments/0180-drone-online-gru/summary.md).

## Known pitfalls

- **One fixed layout and target distribution.** Not a general search benchmark.
- **Privileged PD is not observation-limited.**
- **BC failure is distribution shift.** DAgger's policy is still feedforward.
- **Frame stacking helps but is not enough.** 4-frame BC is 0.50; frame-stack
  DAgger is 1.00.
- **The fixed-window GRU is the strong recurrent baseline.** A true online
  hidden-state GRU is negative at the matched budget (0180); do not claim
  persistent recurrence is better.
- **Wind is one OOD vector in 0177.** 0178 adds held-out magnitudes on one
  axis; 0179 adds one diagonal family. Multi-direction BC regresses x-axis
  while DAgger recovers both. Not general wind robustness.
- No sensor noise, delay, occlusion, or range dropouts.
- Not a benchmark; do not mix with factory scores.
- Do not tune target range, beacon, sweep path, rays, gains, or seeds on test.

## Next

1. Multi-target search or actuator-delay task under a new pre-registration.
2. Sensor-noise/dropout requires a cleaner contract before promotion.
3. Multi-drone search later.

## Version

`world.drone.random-search.v1` / 0.1.0. Not a frozen benchmark.
