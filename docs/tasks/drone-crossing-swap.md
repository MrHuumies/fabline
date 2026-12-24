# Task card — drone crossing-swap separation

- **Task ID:** `world.drone.crossing-swap.v1`
- **Version:** 0.1.9
- **Status:** task audit positive (0207); scripted and learned DAgger baselines
  positive (0208); geometry-shift robustness mixed (0209); coverage DAgger
  recovers all variants (0210); factored local policy generalizes across
  geometries (0211–0212); sensor-range sweep shows retraining works but
  transfer fails (0213); range-augmented local DAgger 1.00 across all masks
  (0214); separation threshold margin mapped (0215); combined geometry ×
  sensor-range coverage DAgger positive (0247; all 10 gates pass, 0.9833 mean
  over 6×3 eval grid); no benchmark freeze
- **World:** `drone` world #2 (2D point-mass, 2 drones)
- **Owner:** FABLINE
- **Date:** 2026-12-24
- **RFC:** [`0049-drone-separation.md`](../rfcs/0049-drone-separation.md)
- **ADR:** [`0131-drone-crossing-swap-geometry-range.md`](../decisions/0131-drone-crossing-swap-geometry-range.md),
  [`0093-drone-crossing-swap-threshold-sweep.md`](../decisions/0093-drone-crossing-swap-threshold-sweep.md),
  [`0092-drone-crossing-swap-range-augmented.md`](../decisions/0092-drone-crossing-swap-range-augmented.md),
  [`0091-drone-crossing-swap-sensor-sweep.md`](../decisions/0091-drone-crossing-swap-sensor-sweep.md),
  [`0090-drone-crossing-swap-local-robustness.md`](../decisions/0090-drone-crossing-swap-local-robustness.md),
  [`0089-drone-crossing-swap-local-bc.md`](../decisions/0089-drone-crossing-swap-local-bc.md),
  [`0088-drone-crossing-swap-coverage.md`](../decisions/0088-drone-crossing-swap-coverage.md),
  [`0087-drone-crossing-swap-robustness.md`](../decisions/0087-drone-crossing-swap-robustness.md),
  [`0086-drone-crossing-swap-bc.md`](../decisions/0086-drone-crossing-swap-bc.md),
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

## Geometry-shift robustness — 0209

The 0208 DAgger policy evaluated on fresh seeds 130150–130169 generalizes to
interior shifts (default/narrow_lane/wide_x/far_start: 0.90 success, 0.00
violations) but degrades near boundary lanes (edge_lane_low 0.55,
edge_lane_high 0.40, mean steps 854/1039) while keeping 0 violations and min
sep ≥9.15. The scripted teacher is 1.00 everywhere; independent fails 0.00 /
1.00 violations; BC is 0.00–0.30. All nine 0209 gates pass; replay exact; no
benchmark freeze.

## Geometry-coverage recovery — 0210

Training DAgger across all six geometry variants (48 teacher + 2 × 48 DAgger
episodes; 14,254 teacher / 90,360 final rows) reaches 1.00 task success / 0
violations on every variant, min separation 8.85–10.25, scores 10.45–10.58,
and 299–323 steps, matching the teacher. The default-trained control remains
0.55/0.40 on boundary lanes; coverage BC is 0.10–0.35 with 0.30–0.65
violations. All ten 0210 gates pass; replay exact (323 actions); no benchmark
freeze.

## Factored local-observation policy — 0211

A shared per-drone policy uses 11 local features: own state, target-relative
dx/dy, and other-drone relative dx/dy masked to zero outside sensor range 60
plus visibility flag. 20 teacher episodes (11,704 rows) + 2 × 20 DAgger
episodes (74,506 rows final). Local BC reaches 0.65 task success / 0.35
violations / min sep 1.50 / score 6.83; local DAgger round 1 is 0.95 / 0
violations / min sep 9.82, round 2 is 0.90 / 0 violations / min sep 9.77 /
score 9.4460 / 419.1 steps vs teacher 1.00 / 0 / 9.94 / 10.4491 / 291.3.
All eleven 0211 gates pass; replay exact; no benchmark freeze.

## Factored local-policy geometry robustness — 0212

Trained on default geometry only (local 20 teacher + 2 × 20 DAgger episodes,
74,506 rows), the local DAgger policy reaches 0.90 default / 0.95 narrow /
0.90 edge_lane_low / 0.85 edge_lane_high / 1.00 wide_x / 1.00 far_start, all
0 violations, min sep 8.72–10.19. Centralized default-trained control stays
0.55/0.40 on edge lanes; local BC mean 0.325. Teacher 1.00 all variants;
independent fails 0.00/1.00. All ten 0212 gates pass; replay exact; no
benchmark freeze.

## Sensor-range sweep and transfer — 0213

Retrained local DAgger reaches 0.95–1.00 task success / 0 violations at every
sensor range 20/40/60/80/100 (min sep 9.67–10.07; local BC mean 0.21).
Transferring the range-60 policy gives 0.00 success / 1.00 violations at range
20, 0.90 / 0.10 violations / min sep 7.92 at range 40, 0.95 at 60, and 0.35 /
0.00 at ranges 80/100 (1,080.8 steps). All eight 0213 gates pass; replay
exact; no benchmark freeze.

## Range-augmented local training — 0214

One local DAgger policy trained across masks 20/40/60/80/100 (25 teacher +
2 × 25 episodes; 14,630 → 97,516 rows) reaches 1.00 task success / 0
violations / min sep 9.87–10.16 / 293–296 steps at every mask. The range-60
control transfers poorly (0.00 / 1.00 violations at 20; 0.95 / 0.05 at 40;
0.75 at 60; 0.20 at 80/100). Augmented BC mean 0.17. All nine 0214 gates pass;
replay exact; no benchmark freeze.

## Separation-threshold sweep — 0215

At threshold 8 teacher is 1.00 (min sep 9.80) and local DAgger 0.85 (0
violations, min sep 9.64); thresholds 2–6 preserve that. Threshold 10 drops to
0.85/0.65; threshold 12 drops to 0.20/0.00 (violations 0.80/0.85). Independent
fails every threshold (0.00 / 1.00 violations); local BC is 0.50 / 0.50
violations at 8. All nine 0215 gates pass; replay exact; no benchmark freeze.

## Combined geometry and sensor-range coverage — 0247

One local-view DAgger policy trained across 6 geometry variants × 5 sensor
ranges `{20,40,60,80,100}` (90 teacher + 2 × 90 episodes; 53,396 → 322,132
rows) evaluated on the 6×3 grid (`{20,60,100}`) over fresh seeds
850150–850169 reaches **0.9833 mean** task success; all 18 combos ≥0.95 (12 at
1.00, six at 0.95), **0 violations**, min separation 8.64–9.68. Range-mismatch
mean is 0.9875 vs control 0.0542; mismatched (non-default/60) 0.9853 vs
control 0.3206. Control (default/range60, 74,506 rows) default/range60 is
1.00 but all mean 0.3583 and range-mismatch 0.0542; augmented BC mean 0.2306
(range20 all 0.00). Teacher 1.00 / 0 violations all geometries; independent
0.00 / violations 1.00 all. Replay exact: default/range60 seed 850150, 301
actions, hash
`3db40c7b1eb77dc80f1cf1cfab325ccd03c2c562bea9e7683735993c169b7b0c`.
All 10 gates pass; no benchmark freeze.

| Gate | Threshold | 0247 |
|---|---|---|
| H1 teacher robust | every geometry task ≥0.80, violations ≤0.05 | pass, 1.00 / 0.00 |
| H2 independent fails | every geometry task ≤0.20, violations ≥0.80 | pass, 0.00 / 1.00 |
| H3 augmented all combos | every combo task ≥0.80, violations ≤0.05, min sep ≥8 | pass, all ≥0.95 / 0.00 / ≥8.64 |
| H4 control default/range60 works | default/range60 control task ≥0.80, violations ≤0.05, min sep ≥8 | pass, 1.00 / 0.00 |
| H5 control range-mismatch weak | every range≠60 combo control ≤0.70 and mean ≤0.40 | pass, max 0.25 / mean 0.0542 |
| H6 augmented over control mismatch | mean mismatch augmented ≥ control +0.30 | pass, 0.9853 vs 0.3206 (+0.6647) |
| H7 augmented over control all | mean all augmented ≥ control +0.30 | pass, 0.9833 vs 0.3583 (+0.6250) |
| H8 augmented BC weak | mean augmented BC ≤0.40 | pass, 0.2306 |
| H9 replay/hash | exact (default/range60 seed 850150) | pass |
| H10 cost | rows/episodes/geometries/ranges/combos/seconds reported | pass |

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
- **Boundary-lane geometry degrades default-only training.** Edge lanes fall
  to 0.40–0.55 task success for the default-trained control; coverage DAgger
  recovers 1.00 on all six fixed variants.
- **Coverage BC still fails.** Geometry coverage does not replace DAgger;
  coverage BC is 0.10–0.35 task success with 0.30–0.65 violations.
- **Local factored policy is sensor-range sensitive under transfer.**
  Retrained at any range 20–100, local DAgger succeeds (0.95–1.00);
  transferring the range-60 policy fails at range 20 and slows at 80/100.
  Range-augmented training yields one policy at 1.00 across all five masks.
- **Combined geometry+range coverage closes both together (0247).** One local
  policy across 6 geometries × 5 ranges reaches 0.9833 mean on the 6×3 grid
  with all combos ≥0.95, 0 violations, min sep ≥8.64; control all mean 0.3583
  and range-mismatch 0.0542; augmented BC 0.2306. Do not retune; item 55 is
  closed for crossing-swap.
- **Separation threshold 8 has ~1.6–1.8 margin.** Threshold 10 drops teacher
  to 0.85 and local DAgger to 0.65; threshold 12 breaks both (0.20/0.00).
- **DAgger round-2 local default is 0.90** (round 1 was 0.95); no test tuning.
- Not a benchmark; do not mix with factory scores.
- Do not tune thresholds, sensor masks, control range, separation_min,
  lane/ranges, controller gains, avoid radius, side gain, seeds, model/DAgger
  budgets, episode budgets, or task on test.

## Next

1. Canonical collision/formation physics only with a separate RFC/ADR.
2. Corridor/formation task variants under RFC 0049 remain open; combined
   geometry × range coverage is closed for crossing-swap (0247).

## Version

`world.drone.crossing-swap.v1` / 0.1.9. Not a frozen benchmark.
