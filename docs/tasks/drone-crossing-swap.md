# Task card — drone crossing-swap separation

- **Task ID:** `world.drone.crossing-swap.v1`
- **Version:** 0.1.1
- **Status:** task audit positive (0207); separation-aware scripted policy
  succeeds, independent fails separation; learned BC weak (0.10) but DAgger
  recovers 0.95 success / 0 violations (0208); no benchmark freeze
- **World:** `drone` world #2 (2D point-mass, 2 drones)
- **Owner:** FABLINE
- **Date:** 2026-12-15
- **RFC:** [`0049-drone-separation.md`](../rfcs/0049-drone-separation.md)
- **ADR:** [`0086-drone-crossing-swap-bc.md`](../decisions/0086-drone-crossing-swap-bc.md),
  [`0085-drone-crossing-swap.md`](../decisions/0085-drone-crossing-swap.md),
  [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md)
- **World card:** [`drone.md`](../worlds/drone.md)

## Phenomenon

Two drones start at opposite ends of a seeded horizontal lane and must swap
positions. Each drone's target is the other's start position, so independent
PD trajectories meet head-on. A task-layer minimum-separation check (8 units)
requires a separation-aware policy to pass around the other drone rather than
through it. The canonical world step and state are unchanged.

## Contract

- 2 drones; 100×100 plane; no obstacles; dt 0.05; max 1,500 steps;
  target_radius 1.0; separation_min 8.0.
- Seeded state: lane `y ~ U(20, 80)`, left x ~ U(10, 25), right x ~
  U(75, 90); seeds 110150–110169; seed parity swaps which id starts left.
- Drones start at opposite lane ends; targets are exact swaps.
- Task-layer separation check every tick including reset; violation if
  pairwise distance `< separation_min`.
- Task success = both drones reach target radius (world success) and no
  separation violation.
- Policies see the canonical state; no partial observability.
- Replay records seed, actions, and policy metadata; deterministic replay must
  reproduce the state hash.

## Baselines

| Policy | Rule |
|---|---|
| independent | PD (`kp=0.2`, `kd=0.5`) to own target |
| separation_aware | same PD + radial repulsion 1.0 + right-hand side gain 3.0 within avoid radius 60.0 |
| hover | zero action |
| random | per-seed uniform random actions in `[-1, 1]` |

## Results — 0207

| Policy | Score | Task success | World success | Violations | Mean min sep | Min min sep | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent | 10.4492 | 0.00 | 1.00 | 1.00 | 0.20 | 0.005 | 239.3 |
| separation-aware | 10.4491 | **1.00** | 1.00 | 0.00 | 11.20 | 9.94 | 291.3 |
| hover | 0.0000 | 0.00 | 0.00 | 0.00 | 64.50 | 54.75 | 1500.0 |
| random | -0.0221 | 0.00 | 0.00 | 0.00 | 53.33 | 19.82 | 1500.0 |

## Gates

| Gate | Threshold | 0207 |
|---|---|---|
| H1 separation-aware success | ≥0.80 | pass, 1.00 |
| H2 separation-aware violations | ≤0.05 | pass, 0.00 |
| H3 independent violations | ≥0.80 | pass, 1.00 |
| H4 independent task success | ≤0.20 | pass, 0.00 |
| H5 separation gap | ≥ +0.60 | pass, +1.00 |
| H6 hover/random fail | both ≤0.20 | pass |
| H7 min separation bound | ≥8.0 | pass, 9.94 |
| H8 separation-aware world success | ≥0.80 | pass, 1.00 |
| H9 replay/hash | exact | pass |
| H10 cost | rows/params reported | pass |

## Learned separation baseline — 0208

Centralized MLP (`world.observe()` 20 features → 4D action) cloned from the
separation-aware teacher on 20 episodes: BC task success 0.10, violations 0.55,
min separation 0.01, score 1.0042. Two DAgger rounds (20 episodes each, 52,821
rows final) reach 0.95 task success, 0.00 violations, min separation 9.90,
score 9.9476, 368.8 steps; teacher is 1.00 / 0.00 / 9.94 / 10.4491 / 291.3.
Round 1 is 0.25 success / 0 violations / min sep 8.37. All nine 0208 gates
pass; replay exact; no benchmark freeze.

## Known pitfalls

- **Task-layer separation only.** The canonical world still has no collision
  damage, contact, or formation physics; this task only checks pairwise
  distance.
- **Independent has high world score but fails.** World score is not the
  discriminator; task success (world success + no violation) is.
- **Min separation margin is modest.** 9.94 vs 8.0; the policy is a scripted
  baseline, not a robust formation controller.
- **Head-on lane only.** Two drones, one lane, one threshold, fixed gains.
- **BC fails; DAgger is required.** BC reaches only 0.10 task success with
  0.55 violations; DAgger reaches 0.95 success / min sep 9.90.
- **Learned policy is centralized and global-view.** No factored/local-observation
  separation policy yet; residual gap 0.05 success / 0.50 score / +78 steps vs
  teacher.
- Not a benchmark; do not mix with factory scores.
- Do not tune separation_min, lane/ranges, controller gains, avoid radius,
  side gain, seeds, model/DAgger budgets, or task on test.

## Next

1. A separation-threshold sweep or corridor/formation variant.
2. Robustness across lane/separation ranges or factored local-observation policies.
3. Canonical collision/damage physics only with a separate RFC/ADR.

## Version

`world.drone.crossing-swap.v1` / 0.1.1. Not a frozen benchmark.
