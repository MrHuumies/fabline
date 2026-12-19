# ADR 0115 — Add a four-drone moving-formation convoy task

- **Status:** accepted; positive scripted moving-formation convoy task audit
  (0231; all 9 gates pass); task-layer formation/corridor constraints with
  existing RFC 0048 moving targets + canonical collision; no learned baseline
  yet; frozen `drone-v0.1` untouched; no benchmark freeze
- **Date:** 2026-12-19
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0114,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0190–0201,
  0224, 0230–0231

## Context

World #2 has static formation convoy (0224), local baseline (0225), geometry
robustness/coverage (0226–0227), observation-noise contract/experiments
(0228–0229), and actuation-delay contract/sweep (0230). The world card lists
moving targets (RFC 0048) and formation as open axes; no task yet combines a
moving target formation with multi-drone formation convoy constraints. A new
task-layer contract can reuse existing canonical `target_velocities` and
opt-in collision without adding new canonical state.

## Decision

Add `world.drone.moving-formation.v1` (experiment 0231):

- four drones at seeded diamond/cross formation around `(24, lane_y)`,
  lane center `y ~ U(40,60)`, formation radius `~ U(7,9)`, base angle
  `{0, π/4}`; targets are antipodal slots around moving target center initially
  `(60, lane_y)` with constant velocity `(0.6, 0)` world units/s;
- canonical collision radius 1.0, 1,500 max steps, target radius 1.0; no new
  canonical state; default world behavior unchanged;
- task-layer constraints every tick including reset: formation radius ≤11.0
  (max distance to centroid), corridor band `|y-lane_y|≤20.0`; task success =
  world success and no formation/corridor violation;
- policies: independent PD, generic separation-aware PD, moving-slot formation
  teacher (`MovingFormationTeacher`: smoothstep rotation/translation with
  target-velocity feedforward, rotation_steps 420), hover, per-seed random;
- formal fresh seeds 490150–490169; validation pilot 480150–480169; replay
  moving teacher seed 490150;
- no learned baseline in this task audit; frozen `drone-v0.1` untouched; no
  benchmark freeze.

## Consequences

- Formal 0231: moving teacher 1.00 task/world success / 0 collisions / 0
  formation violations / 0 corridor violations / min sep 9.94 / peak formation
  radius 9.88 (limit 11.0) / 374.9 steps / score 10.2617; independent PD 0.00
  task/world / collisions 1.00 / min sep 0.35 / peak 11.26; separation-aware
  avoidance 0.00 task/world / collisions 0.85 / violations 1.00 / peak 23.13;
  hover/random 0.00 task (random collisions 0.25, violations 1.00, peak 60.44).
  All nine gates pass.
- Replay exact: seed 490150, 375 actions, hash
  `c8dec4e3c736961ac73a2395c4c7302456ab0a80b638c3b75784922962f69d97`.
- Adds a moving-target formation convoy task axis distinct from static 0224;
  teacher succeeds with velocity feedforward and zero violations; collision and
  formation constraints both discriminate baselines.
- Learned moving-formation baseline remains next; no benchmark freeze.
- Frozen `drone-v0.1` and default world/collision behavior unchanged.

## Alternatives

- **Modify 0224 static formation task.** Rejected: closed historical contract;
  add a new task ID/card instead.
- **Add new canonical moving-formation state.** Rejected: existing RFC 0048
  target velocities plus task-layer constraints suffice.
- **Add learned baseline in same slice.** Deferred; keep scripted task audit
  separate first.
- **Promote into frozen `drone-v0.1`.** Rejected: frozen benchmark immutable;
  any promotion requires a future benchmark version.
