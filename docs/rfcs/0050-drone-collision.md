# RFC 0050 — Opt-in canonical drone–drone collision contract

- **Status:** accepted; opt-in canonical collision physics; 0216 two-drone
  task audit positive; 0217 radius sweep maps wide margin through radius 8 and
  break at 12; 0218 four-drone all-pairs crossing task audit positive; 0219
  shared local-view BC/DAgger mixed/negative (DAgger 0.75 success / 0
  collisions, 3 gates fail); 0220 settle-aware four-drone corridor-swap audit
  positive; 0221 robust settle-7 teacher + local BC/DAgger positive; 0222
  corridor geometry-shift robustness mixed (interior 1.00, edge_lane_high
  0.85, safety preserved, H5 fails); 0223 corridor geometry-coverage DAgger
  mixed (training variants + lane held-outs 1.00, heldout_compact_x 0.30,
  H6 fails); 0224 formation-convoy corridor task audit positive (formation
  teacher 1.00/0 collisions/0 formation+corridor violations; independent
  collides 1.00; avoidance task 0.00); 0225 local-view BC/DAgger positive
  (17-feature local DAgger 1.00 task/world/0 collisions/0 violations; BC fails;
  phase ablation no benefit); 0226 formation geometry robustness mixed (lane
  and formation-radius shifts transfer, travel shifts break formation
  constraint with zero collisions; H6 fails); 0227 travel-span coverage DAgger
  positive (coverage 1.00/0 collisions/0 violations all training + held-out
  travel shapes; control travel mean 0.4833; BC 0.00); 0228 local observation
  noise mixed (clean DAgger 1.00 at noise 0–0.02 → 0.00 at 0.2; noisy 48-ep
  BC/DAgger partial max-noise recovery 0.45/0.60 but H7/H8 all-level robust
  gates fail, 8/10 gates; RFC 0052); 0229 noise-history filtering negative/mixed
  (stack BC/DAgger max-noise task 0.30/0.60 vs single 0.60/0.70; stack
  formation violations 0.40–0.70; H3–H6 fail, 4/8 gates); 0230 actuation-delay
  sweep mixed (teacher 1.00 through delay25, breaks at30; local DAgger 1.00
  through15, 0.90/violations0.10 at20, fails25–30; H6 fails, 8/9 gates; RFC
  0053); 0231 moving-formation convoy task audit positive (moving teacher 1.00
  task/world/0 collisions/0 violations/min sep9.94/peak9.88; independent
  collides1.00; generic avoidance 0.00 task/1.00 violations; hover/random fail;
  9/9 gates); 0232 moving-formation local BC/DAgger positive (17-feature local
  DAgger 1.00 task/world/0 collisions/0 violations/min sep9.90/score10.2617
  matches teacher; local BC fails 0.00/0.80 collisions; 20-feature phase-aware
  ablation also 1.00 but no meaningful gain; 12/12 gates); 0233
  moving-formation geometry/target-velocity robustness mixed/negative (default/
  small-formation/slow-target 1.00; lane/travel/large/fast/reverse/vertical
  degrade with collisions or violations; mean BC 0.0000 vs DAgger 0.4091;
  teacher 1.00 all; independent 0.00/collisions 1.00 all; H5–H8 fail, 7/11
  gates); 0234 moving-formation geometry/target-velocity coverage DAgger
  positive (1.00 on 14/15 variants and 0.95 on large_formation with 0.05
  formation violations / 0 collisions; mean coverage 0.9967 vs control 0.4733
  vs coverage BC 0.0233; four held-out variants 1.00; teacher 1.00 all;
  independent 0.00/collisions 1.00 all; 13/13 gates); 0235 moving-formation
  local observation-noise robustness mixed (clean DAgger 1.00 at noise
  0–0.02/0.10, 0.95 at 0.05, 0.50 at 0.20; noisy DAgger 0.75–0.80 with 0.15
  collisions/0.10 violations all levels; noisy BC 0.40–0.70 with violations up
  to 0.60; H5/H7/H8 fail, 7/10 gates; RFC 0052); 0236 moving-formation
  actuation-delay sweep mixed (teacher 1.00/0/0 through delay 20, 0.95 at 25,
  breaks at 30; local DAgger 0.95 at delay 0–3, 1.00 at 5, 0.95 at 8–10, 0.85
  at 12, 0.75/0.20 collisions at 15, 0.65/0.30 formation violations at 20,
  fails 25–30; local BC 0.00/0.05; H6 fails, 8/9 gates; RFC 0053); 0237
  moving-formation delay-augmented DAgger positive (1.00 task/world / 0
  collisions / 0 violations at every delay 0–20 including held-out
  {1,3,5,10,15}; robust mean 1.00 vs control 0.905 vs delayed BC 0.46;
  high-delay mean 1.00 vs control 0.80; fails 25–30; 12/12 gates); 0238
  moving-formation wind robustness mixed (wind DAgger 1.00 task/world / 0
  collisions / 0 violations on all nine variants including held-out y/diagonal
  winds; control all 0.7444 / nonzero 0.7250; wind BC 0.0222; H3 default
  control and H9 nonzero improvement fail, 10/12 gates); 0239 moving-formation
  velocity-aware observation extrapolation negative (17-feature local and
  19-feature velocity-aware both 0.6125 extrap mean; H7/H8 fail, 8/10 gates);
  0240 extrapolation-velocity coverage DAgger positive (1.00 task/world / 0
  collisions / 0 violations on all nine evaluated variants incl four held-out
  velocities; control extrap mean 0.6625 vs coverage 1.0000; coverage BC
  0.0333; all 12 gates); 0241 noise-augmented extrapolation-velocity coverage
  mixed (8/11 gates; H5/H7/H8 fail; high-noise mean 0.00 → 0.88 but
  vertical/reverse/slow retain formation violations/collisions and clean
  transfer regresses); frozen `drone-v0.1` untouched; no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0046, RFC 0049, ADR 0067, ADR 0094,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-collision-swap.md), experiment 0216

## Summary

Add an opt-in canonical drone–drone collision radius to the 2D drone world.
When `drone_collision_radius > 0.0`, pairs of alive drones whose center
distance is at most the radius collide after movement; both are marked dead
with zero velocity. The default radius is `0.0`, which preserves all existing
world behavior and hashes. The first task using the mechanic is a canonical
collision-swap audit.

## Motivation

RFC 0049 opened task-layer pairwise separation. A task-layer check can fail a
trajectory after the fact, but the canonical world itself has no collision
outcome. Canonical collision physics is needed for future tasks where contact
changes state (death/failure) and must be visible to replay and state hashes.
The mechanic is opt-in so existing frozen/frozen-ladder-adjacent tasks and
frozen factory benchmarks are untouched.

## Contract

- `DroneConfig.drone_collision_radius: float = 0.0`; must be non-negative.
  `0.0` disables collision exactly as before.
- In `DroneWorld.step`, after movement/obstacle checks, when radius > 0:
  alive drone pairs with center distance `<= drone_collision_radius` both
  become `alive=False`, `vx=vy=0`, battery non-negative; no new state field is
  needed because `DroneBody.alive` is already canonical.
- Collision occurs in the same fixed step as movement and before success/done
  computation; all-dead sets `done=True`, success requires both alive.
- Deterministic and replayable: canonical state hash and `DroneReplay` actions
  reproduce collision outcomes.
- Task-layer interpretation (e.g., `world.drone.collision-swap.v1`) is a
  separate task card; this RFC only defines the canonical collision behavior.

## Test plan

- Unit tests: negative collision radius rejected; default `0.0` keeps
  overlapping drones alive; enabled radius marks both drones dead and ends the
  episode.
- Existing drone-world tests and state-hash/replay tests remain green.
- 0216 collision-swap audit: independent PD collides/dies (task 0.00,
  collision 1.00); separation-aware PD succeeds 1.00 / 0 collisions / min sep
  9.94; hover/random fail; replay exact.
- 0217 collision-radius sweep: independent collides 1.00 for radii ≥0.5;
  teacher/local DAgger stay 1.00/0.90 through radius 8 (min sep 9.93/9.74),
  drop at 10 (0.95/0.80), and break at 12 (0.10/0.00, 0.90 collisions).
- 0218 four-drone collision-crossing audit: independent PD collides 1.00
  (task 0.00, min sep 0.31); all-pairs separation-aware PD succeeds 1.00 /
  0 collisions / min sep 7.81; hover/random fail; replay exact.
- 0219 learned local baseline: shared 17-feature BC/DAgger under canonical
  collision; local DAgger 0.75 success / 0 collisions / min sep 5.96 vs
  teacher 0.95 / 9.8477; local BC 0.15 / 0.15 collisions; 3 gates fail
  (mixed/negative); no benchmark freeze.
- 0220 corridor-swap task audit: four drones on one seeded lane swap across
  a corridor; settle-aware all-pairs teacher (`settle_radius=5`) resolves
  parked-neighbor settling; independent collides 1.00 (task 0.00, min sep
  0.003); teacher 1.00 / 0 collisions / min sep 7.62; hover/random fail;
  replay exact; frozen `drone-v0.1` untouched; no benchmark freeze.
- 0221 learned corridor baseline: robust settle-7 teacher and shared 17-feature
  local BC/DAgger; teacher/DAgger both 1.00 success / 0 collisions / min sep
  6.97, DAgger score 10.4181 matches teacher 10.4183; local BC fails (0.00
  success / 1.00 collisions); 11 gates pass; frozen `drone-v0.1` untouched;
  no benchmark freeze.
- 0222 corridor geometry robustness: one default-geometry local DAgger policy
  on six fixed variants; interior and edge_lane_low 1.00, edge_lane_high 0.85,
  zero collisions/min sep ≥4.57 everywhere; H5 boundary-degradation gate fails
  (edge mean 0.925 vs interior 1.00, gap 0.075), 8/9 gates pass; mixed; no
  benchmark freeze.
- 0223 corridor geometry-coverage DAgger: coverage policy 1.00 on all six
  training variants and both lane held-outs (edge_lane_high control 0.60 →
  1.00, edge mean 0.80 → 1.00 +0.20), zero collisions/min sep ≥6.51
  everywhere, but heldout_compact_x 0.30 vs control 0.90; H6 held-out transfer
  fails (9/10 gates); coverage BC mean 0.3056; mixed; no benchmark freeze.
- 0224 formation-convoy corridor task audit: four drones execute a rotating
  formation translation across a corridor with task-layer formation-radius
  ≤11 and corridor ±20 constraints under canonical collision; formation
  teacher 1.00 task/world success / 0 collisions / 0 violations / min sep 9.43
  / peak formation radius 8.85; independent collides 1.00/dies; generic
  separation-aware avoidance fails task (0.00 task, world 0.25, violations
  1.00, peak formation radius 22.49); hover/random fail; all 9 gates pass; no
  learned baseline; no benchmark freeze.
- 0225 learned formation-convoy baseline: shared 17-feature local-view
  BC/DAgger trained under canonical collision; local DAgger 1.00 task/world
  success / 0 collisions / 0 formation+corridor violations / min sep 9.06 /
  peak formation radius 8.96 / score 10.3714 matches teacher; local BC fails
  (0.05 task, 0.40 collisions); 20-feature phase-aware ablation also reaches
  1.00 with 0 violations but no benefit (min sep 8.59, 471.3 steps vs 9.06,
  467.3), phase BC fails 0.00/0.90 collisions; all 12 gates pass; no benchmark
  freeze.
- 0226 formation geometry robustness: one default-trained local DAgger policy
  on seven variants; lane and formation-radius shifts reach 0.90–1.00 task
  success / 0 collisions / 0 formation+corridor violations, while
  `wide_travel` task 0.50 (world 1.00, zero collisions, formation violations
  0.50, peak formation radius 12.53) and `far_travel` task 0.00 (world 0.60,
  zero collisions, formation violations 1.00, peak 16.16); safety preserved
  everywhere (min sep ≥5.60) but H6 constraints preserved fails (9/10 gates);
  mixed; no benchmark freeze.
- 0227 travel-span coverage DAgger: control default-only vs coverage over four
  travel spans (default 24/76, short 30/70, wide 18/82, far 14/86) with three
  held-out travel shapes (span58 21/79, offset64 20/84, very_far 10/90);
  coverage DAgger 1.00 task/world / 0 collisions / 0 violations / min sep ≥7.82
  / peak formation radius ≤9.30 on all seven variants, control travel mean
  0.4833, coverage BC mean 0.00; all 10 gates pass; no benchmark freeze.
- 0228 local observation-noise robustness under RFC 0052: clean DAgger 1.00 at
  noise 0–0.02, 0.80 at 0.05, 0.05 at 0.10, 0.00 at 0.20; noise-augmented
  48-episode BC/DAgger reach 0.90/0.85/0.80/0.55/0.45 and
  0.50/0.50/0.55/0.55/0.60 task success across noise 0–0.2, improving max-noise
  success from 0.00 to 0.45/0.60 but failing H7/H8 all-level robust gates due
  collisions/violations (8/10 gates); mixed; no benchmark freeze.
- 0229 fixed-window history filtering under observation noise: 4-frame stack
  vs single-frame at matched 48-episode noisy budget; single BC/DAgger task
  success 0.75/0.65, 0.90/0.65, 0.85/0.65, 0.75/0.65, 0.60/0.70 vs stack
  0.55/0.40, 0.50/0.40, 0.50/0.40, 0.50/0.40, 0.30/0.60 across noise 0–0.2;
  stack formation violations 0.40–0.70; H3–H6 fail (4/8 gates); negative/mixed;
  no benchmark freeze.
- 0230 actuation-delay sweep under RFC 0053: teacher 1.00 task/world / 0
  collisions / 0 violations through delay 25, breaks at delay 30; local DAgger
  1.00 through delay 15, 0.90 task / violations 0.10 / peak 11.15 at delay 20,
  fails delays 25–30; local BC 0.00 all delays; independent 0.00 / collisions
  1.00; hover/random 0.00; H6 fails (8/9 gates); mixed; no benchmark freeze.
- 0231 moving-formation convoy task audit: four drones swap to antipodal slots
  around a moving target formation (target velocity (0.6,0), RFC 0048) with
  task-layer formation radius ≤11 and corridor ±20 under canonical collision;
  moving teacher 1.00 task/world / 0 collisions / 0 violations / min sep 9.94 /
  peak formation radius 9.88; independent collides 1.00; generic separation
  avoidance 0.00 task / 1.00 violations (peak 23.13); hover/random fail; all 9
  gates pass; no learned baseline; no benchmark freeze.
- 0232 moving-formation local BC/DAgger: shared 17-feature local DAgger 1.00
  task/world success / 0 collisions / 0 formation+corridor violations / min
  sep 9.90 / peak formation radius 10.53 / score 10.2617 matches moving
  teacher; local BC fails 0.00 success / 0.80 collisions / peak 76.24; 20-feature
  phase-aware ablation also 1.00 (min sep 10.00, peak 10.39, score 10.2615) but
  no meaningful gain; phase BC fails 0.00 / 0.90 collisions; all 12 gates pass;
  no benchmark freeze.
- 0233 moving-formation geometry/target-velocity robustness: local DAgger
  preserves default/small-formation/slow-target at 1.00 (single 0232 policy)
  but lane shifts collide (low 0.15/0.85, high 0.70/0.30), travel shifts fail
  collisions+formation constraints (0.85–1.00 collisions, 1.00 violations,
  peaks 16.28/22.94), large formation 0.65/0.35 collisions, fast target
  0.00/1.00 collisions, reverse timeout, vertical corridor violations 1.00;
  mean BC 0.0000 vs DAgger 0.4091; teacher 1.00 all; independent 0.00/collisions
  1.00 all; H5–H8 fail (7/11 gates); mixed/negative; no benchmark freeze.
- 0234 moving-formation geometry/target-velocity coverage DAgger: coverage
  policy trained across all 11 0233 variants reaches 1.00 on 14/15 variants
  and 0.95 on large_formation (0.05 formation violations, 0 collisions); mean
  coverage 0.9967 vs control 0.4733 vs coverage BC 0.0233; all four held-out
  variants 1.00; teacher 1.00 all; independent 0.00/collisions 1.00 all; all 13
  gates pass; no benchmark freeze.
- 0235 moving-formation local observation-noise robustness (RFC 0052): clean
  DAgger 1.00 at noise 0–0.02/0.10, 0.95 at 0.05, 0.50 at 0.20; noisy DAgger
  0.75–0.80 with 0.15 collisions/0.10 violations all levels (H6 passes, H8
  fails); noisy BC 0.40–0.70 with violations up to 0.60 (H5/H7 fail); 7/10
  gates; mixed; no retune; no benchmark freeze.
- 0236 moving-formation actuation-delay sweep (RFC 0053): teacher 1.00/0/0
  through delay 20, 0.95 at 25, breaks at 30; local DAgger 0.95 at delay 0–3,
  1.00 at 5, 0.95 at 8–10, 0.85 at 12, 0.75/0.20 collisions at 15, 0.65/0.30
  formation violations at 20 (peak 11.69), fails 25–30; local BC 0.00/0.05;
  H6 fails (8/9 gates); mixed; no retune; no benchmark freeze.
- 0237 moving-formation delay-augmented DAgger (RFC 0053): delayed DAgger 1.00
  task/world / 0 collisions / 0 violations at every delay 0–20 including
  held-out {1,3,5,10,15}; robust mean 1.00 vs control 0.905 vs delayed BC 0.46;
  high-delay mean 1.00 vs control 0.80; fails 25–30; all 12 gates pass;
  positive; no benchmark freeze.
- 0238 moving-formation wind robustness/wind-augmented DAgger: wind DAgger 1.00
  task/world / 0 collisions / 0 violations on all nine variants (five x-axis
  training + four held-out y/diagonal winds); control all mean 0.7444 / nonzero
  0.7250; wind BC 0.0222; H3 default control and H9 nonzero improvement fail
  (+0.275 < +0.30), 10/12 gates; mixed; no retune; no benchmark freeze.
- 0239 moving-formation velocity-aware observation extrapolation: 17-feature
  local and 19-feature velocity-aware DAgger both mean 0.6125 on unseen
  velocities (fast 0.60 vs 0.35, vertical 0.85 vs 1.00, reverse 0.00 vs 0.10);
  default and very-slow 1.00; BC 0.00; H7/H8 fail, 8/10 gates; negative feature
  gain; no retune; no benchmark freeze.
- 0240 moving-formation extrapolation-velocity coverage DAgger: 15-variant
  coverage (11 base + four extrapolation velocities, 75 teacher + 2 × 75
  DAgger) yields 1.00 task/world / 0 collisions / 0 formation+corridor
  violations on all nine evaluated variants including four fresh held-out
  velocities `(0.2,0)`, `(1.6,0)`, `(0,0.45)`, `(-1.4,0)` (min sep ≥6.94, peak
  ≤10.57); control extrapolation mean 0.6625 (fast 0.65/0.25 formation
  violations, reverse 0.00/1.00 collisions) vs coverage 1.0000; coverage BC
  0.0333; teacher 1.00 / 0 / 0 all, independent 0.00 / collisions 1.00 all;
  all 12 gates pass; positive; no retune; no benchmark freeze.
- 0241 moving-formation noise-augmented extrapolation-velocity coverage DAgger:
  8/11 gates (H5/H7/H8 fail); noisy coverage lifts high-noise mean success
  0.00 → 0.88 and keeps default/fast 1.00 across noise 0–0.2, but
  vertical/reverse/slow held-out variants retain formation violations/collisions
  (reverse at noise 0.20 0.10 collisions, min sep 0.85) and clean transfer
  regresses (zero-noise mean 0.84 vs control 0.99); noisy BC high-noise 0.12;
  mixed; no retune; no benchmark freeze.

## Kill or rescope if

- default-config behavior or state hashes change;
- collision resolution is nondeterministic or order-dependent;
- the mechanic requires new canonical state fields beyond `alive`;
- a learned baseline or benchmark freeze is implied without a separate
  decision.
