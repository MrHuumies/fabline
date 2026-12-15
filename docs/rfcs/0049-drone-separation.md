# RFC 0049 — Drone separation and crossing-swap contract

- **Status:** accepted; task-layer separation contract; canonical opt-in
  collision defined separately in RFC 0050 / experiment 0216
- **Date:** 2026-12-15
- **Related:** RFC 0046, RFC 0047, RFC 0048, ADR 0067, ADR 0085,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-crossing-swap.md), experiment 0207

## Summary

Add a task-layer pairwise minimum-separation contract for the 2D drone world,
starting with a two-drone crossing-swap task. Drones start at opposite ends of
a seeded lane and must swap positions without ever coming closer than
`separation_min`. The canonical world step and state remain unchanged; this is
a task-layer coordination constraint, not collision physics or damage.

## Motivation

World #2 has deterministic two-drone tasks for search, reports, and moving
targets, but no task that tests mutual separation or crossing coordination.
The report tasks keep drone roles spatially separated; they do not test
passing behavior. The first separation slice should be a scripted task audit
before any learned policy or canonical collision mechanic is considered.

## Contract

- World: 100×100 plane, 2 drones, no obstacles, fixed step, `max_steps=1500`,
  `target_radius=1.0`, `drone_radius=0.5`; canonical state unchanged.
- Task-layer `separation_min = 8.0`.
- Seeded initial state: lane `y ~ U(20, 80)`, left x ~ U(10, 25), right x ~
  U(75, 90). Drones start at opposite ends of the lane and targets are each
  other's start positions; seed parity swaps which drone id starts left.
- Pairwise separation is checked at every tick including the initial state.
  A **separation violation** occurs if the distance is `< separation_min`.
- **Task success** requires both drones to reach their targets (world success)
  and no separation violation during the episode. World success is reported
  separately; a violation after/before reaching targets still fails the task.
- Policies are scripted baselines: independent PD, separation-aware PD
  (repulsion plus right-hand passing side force when within avoid radius),
  hover, and random. Learned baselines are a later slice.
- Replay records the seed, action sequence, and policy metadata; canonical
  replay must reproduce the same state hash.

## Test plan

- Unit tests: config validation, seeded start/target geometry, action shapes,
  deterministic replay hash, and smoke report.
- 0207 task audit seeds 110150–110169: separation-aware success ≥0.80,
  violations ≤0.05, min separation ≥8; independent violation ≥0.80 and task
  success ≤0.20; hover/random fail; replay exact.
- Learned baseline 0208: centralized BC from separation-aware teacher fails
  (0.10 success, 0.55 violations); two DAgger rounds recover 0.95 success,
  0.00 violations, min sep 9.90; replay exact.
- Geometry-shift robustness 0209: DAgger generalizes to interior shifts
  (0.90 success, 0 violations) but drops to 0.55/0.40 on boundary lanes while
  preserving safety; teacher 1.00 on all variants.
- Geometry-coverage DAgger 0210: training across all six variants reaches 1.00
  task success / 0 violations on every variant (min sep 8.85–10.25), while
  coverage BC remains 0.10–0.35.
- Factored local-observation baseline 0211: 11-feature per-drone observation
  (other masked outside 60); local BC 0.65 success / 0.35 violations; local
  DAgger round 2 0.90 success / 0 violations / min sep 9.77; teacher 1.00.
- Factored local geometry robustness 0212: trained on default only, local
  DAgger reaches 0.85–1.00 across all six variants with 0 violations and min
  sep ≥8.72; centralized default control 0.55/0.40 on boundary lanes.
- Local sensor-range sweep 0213: retrained local DAgger 0.95–1.00 / 0
  violations at ranges 20–100; range-60 transfer gives 0.00 / 1.00 violations
  at range 20 and 0.35 at 80/100.
- Range-augmented local DAgger 0214: one policy trained across masks 20–100
  reaches 1.00 / 0 violations at every mask; range-60 control transfers poorly
  (0.00 at 20, 0.20 at 80/100).
- Separation-threshold sweep 0215: threshold 8 gives teacher 1.00 / local
  DAgger 0.85 with ~1.6–1.8 margin; threshold 10 0.85/0.65; threshold 12
  0.20/0.00; independent fails all thresholds.
- If the scripted audit fails, do not add a learned baseline to it.

## Kill or rescope if

- separation is not a real discriminator (independent also succeeds without
  violations);
- the violation check cannot be applied deterministically without changing
  canonical state;
- the task becomes a general collision/physics benchmark accidentally;
- a canonical collision/damage mechanic is implied without a separate RFC/ADR.
