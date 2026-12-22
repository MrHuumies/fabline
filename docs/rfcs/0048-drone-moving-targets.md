# RFC 0048 — Moving targets and delayed reports

- **Status:** accepted
- **Date:** 2026-12-11
- **Related:** RFC 0046, RFC 0047, ADR 0078, experiment 0190

## Summary

Add optional constant-velocity targets to the 2D drone world and a task-layer
moving-target delayed report. Static tasks keep zero target velocity and their
existing canonical hashes. Moving targets use an explicit per-target velocity in
canonical state; the world reflects them at the plane bounds on the fixed tick.

## Motivation

The existing report tasks use a static target. A delayed exact position is still
exact when the target does not move, so delay cannot be tested. A linearly
moving target makes the report age: a stale-position receiver fails while a
motion-model receiver intercepts.

## Contract

- `DroneConfig.target_velocities: tuple[tuple[float,float], ...] = ()`.
  Empty means static; otherwise the length must equal `n_drones`.
- `DroneState.target_velocities` mirrors the config and is updated on each step.
- `DroneState.canonical()` includes `target_velocities` only when non-empty.
  This preserves static task hashes.
- `DroneWorld.step` advances targets by `velocity * dt` and reflects velocity at
  `[0, width]`/`[0, height]` before computing distances, success, and reward.
- `info()` exposes `target_velocities` only when non-empty.
- The moving-report task sends one full `(x, y)` report after the scout sees the
  target; delivery is delayed by a task-configured number of steps.
- Replay still stores actions only; the seed + config + target velocities
  reconstruct the episode.

## Non-goals

- acceleration, turning, patrols, occlusion, or target collision;
- target-aware blind policies;
- changing static task hashes or expected results;
- freezing a benchmark.

## Validation

- Core tests: moving target advances, reflects, changes the hash; static states
  omit the field and keep the existing hashes.
- Task audit 0190: lead 1.00, naive 0.00, immediate 1.00, no report 0.00; all
  gates pass.
- Learned receiver 0191: BC 1.00, DAgger 1.00 on the 31-feature observation;
  saturated baseline.
- Delay sweep 0192: lead 1.00 and naive 0.00 at delays 0–90; the sweep is flat,
  so delay is fully compensable at this speed.
- Fast regime 0193: velocity 1.8, 600 steps; lead falls 1.00 → 0.95 → 0.60 →
  0.45 at delays 0/30/60/90, naive stays 0.00; delay matters when the
  interception budget is tight.
- Learned long-delay receiver 0194: DAgger 0.80/0.50 vs lead 0.60/0.45 at
  delays 60/90; H1 was mis-specified, so the run is formally mixed.
- Bouncing-target delayed report 0195: boundary bounce; report includes target
  velocity; lead 1.00 vs stale 0.00/naive 0.00; velocity is needed after the
  turn.
- Learned bouncing receiver 0196: BC 1.00, slightly faster than the teacher;
  saturated baseline.
- Bouncing speed sweep 0197: speed 0.2/0.4 stale works; 0.5 stale 0.35; 0.6+
  stale 0.00; lead 1.00 throughout.
- Cross-speed learned bouncing receiver 0198: trained at 0.6, in-distribution
  1.00, cross-speed mean 0.01; generalization fails.
- Multi-speed learned bouncing receiver 0199: train speeds 1.00, held-out 0.7/0.9
  1.00, held-out 0.3 0.00; cross mean 0.889.
- Dense-speed learned bouncing receiver 0200: DAgger 1.00 at all 17 eval speeds
  on fresh seeds; BC 0.90–1.00; all gates pass.
- Delay × speed grid 0201: lead 1.00 in 24/25 cells, 0.85 at speed 1.0/delay 60;
  stale 1.00 at 0.2/0.4 and 0.00 at 0.6+.
- Cost-aware report precision 0202: oracle/learned net 8.3665 vs always-state
  7.3665; always-position 0.50; all gates pass.
- Noisy partial-observation report precision 0203: ±1.0 position-only decision
  noise; learned net 8.3126 vs always-state 7.4126 vs oracle 8.4126; all gates
  pass.
- Geometry-leak audit + leak-free noise sweep 0204: full view leaks target
  position via scout state; leak-free net 8.1126 at noise 1 → 7.1115 at noise
  10 (below always-state 7.4126); all gates pass.
- Leak-free threshold sweep + calibration audit 0205: no single threshold spans
  noise; t=0.3 matches oracle at noise 0, t=0.05 beats always-state at noise
  10–12; 16-seed validation calibration mixed; all gates pass.
- Validation-size + full-cutoff calibration 0206: N=256 never regresses vs
  fixed 0.20, matches oracle at noise 0, gains +0.40/+0.80 at noise 10/12;
  all gates pass.
- Moving-formation convoy 0231: `world.drone.moving-formation.v1` combines
  RFC 0048 constant-velocity targets with four-drone formation/corridor
  constraints and canonical collision; moving-slot teacher 1.00 task/world /
  0 collisions / 0 formation/corridor violations / min sep 9.94 / peak
  formation radius 9.88; independent PD collides 1.00; generic avoidance 0.00
  task / 1.00 violations; hover/random fail; all 9 gates pass; no learned
  baseline; frozen `drone-v0.1` untouched.
- Moving-formation local BC/DAgger 0232: shared 17-feature local DAgger 1.00
  task/world success / 0 collisions / 0 formation/corridor violations / min
  sep 9.90 / score 10.2617 matches moving teacher; local BC fails 0.00 success
  / 0.80 collisions; 20-feature phase-aware ablation also 1.00 (min sep 10.00,
  score 10.2615) but no meaningful gain; all 12 gates pass; frozen
  `drone-v0.1` untouched.
- Moving-formation robustness 0233: geometry and target-velocity shifts of the
  0232 local policy are mixed/negative; default/small-formation/slow-target
  1.00, but lane/travel/large/fast/reverse/vertical variants degrade with
  collisions or violations; mean BC 0.0000 vs DAgger 0.4091; teacher 1.00 all,
  independent 0.00/collisions 1.00 all; H5–H8 fail (7/11 gates); no retune;
  frozen `drone-v0.1` untouched.
- Moving-formation coverage DAgger 0234: coverage policy trained across all 11
  0233 variants reaches 1.00 on 14/15 variants and 0.95 on large_formation
  (0.05 formation violations, 0 collisions); mean coverage 0.9967 vs control
  0.4733 vs coverage BC 0.0233; all four held-out variants 1.00; teacher 1.00
  all; independent 0.00/collisions 1.00 all; all 13 gates pass; frozen
  `drone-v0.1` untouched.
- Moving-formation observation-noise robustness 0235 (RFC 0052): clean DAgger
  1.00 at noise 0–0.02/0.10, 0.95 at 0.05, 0.50 at 0.20; noisy DAgger
  0.75–0.80 with 0.15 collisions/0.10 violations all levels (H6 passes, H8
  fails); noisy BC 0.40–0.70 with violations up to 0.60 (H5/H7 fail); 7/10
  gates; mixed; no retune; frozen `drone-v0.1` untouched.
- Moving-formation actuation-delay sweep 0236 (RFC 0053): teacher 1.00/0/0
  through delay 20, 0.95 at 25, breaks at 30; local DAgger 0.95 at delay 0–3,
  1.00 at 5, 0.95 at 8–10, 0.85 at 12, 0.75/0.20 collisions at 15, 0.65/0.30
  formation violations at 20 (peak 11.69), fails 25–30; local BC 0.00/0.05;
  H6 fails (8/9 gates); mixed; frozen `drone-v0.1` untouched.
- Moving-formation delay-augmented DAgger 0237 (RFC 0053): delayed DAgger 1.00
  task/world / 0 collisions / 0 violations at every delay 0–20 including
  held-out {1,3,5,10,15}; robust mean 1.00 vs control 0.905 vs delayed BC 0.46;
  high-delay mean 1.00 vs control 0.80; fails 25–30; all 12 gates pass; frozen
  `drone-v0.1` untouched.
- Moving-formation wind robustness/wind-augmented DAgger 0238: wind DAgger 1.00
  task/world / 0 collisions / 0 violations on all nine variants (five x-axis
  training + four held-out y/diagonal winds); control all mean 0.7444 / nonzero
  0.7250; wind BC 0.0222; H3 default control and H9 nonzero improvement fail
  (+0.275 < +0.30), 10/12 gates; mixed; no retune; frozen `drone-v0.1`
  untouched.
- Moving-formation velocity-aware observation extrapolation 0239: 17-feature
  local and 19-feature velocity-aware DAgger both mean 0.6125 on unseen
  velocities (fast 0.60 vs 0.35, vertical 0.85 vs 1.00, reverse 0.00 vs 0.10;
  default and very-slow 1.00); BC 0.00; H7/H8 fail, 8/10 gates; negative
  feature gain; no retune; frozen `drone-v0.1` untouched.
- Moving-formation extrapolation-velocity coverage DAgger 0240: adding the four
  0239 extrapolation velocities to the 11-variant coverage set (15 variants,
  75 teacher + 2 × 75 DAgger) yields 1.00 task/world / 0 collisions / 0
  violations on all nine evaluated variants including four fresh held-out
  velocities `(0.2,0)`, `(1.6,0)`, `(0,0.45)`, `(-1.4,0)` (min sep ≥6.94, peak
  ≤10.57); control extrapolation mean 0.6625 (fast 0.65, reverse 0.00) vs
  coverage 1.0000; coverage BC 0.0333; all 12 gates pass; positive; no retune;
  frozen `drone-v0.1` untouched.
- Moving-formation noise-augmented extrapolation-velocity coverage DAgger 0241:
  mixed (8/11 gates; H5/H7/H8 fail); noisy coverage raises high-noise mean
  success 0.00 → 0.88 and keeps default/fast at 1.00 across noise 0–0.2, but
  vertical/reverse/slow held-out variants retain formation violations/collisions
  (vertical 0.30–0.45, reverse 0.15–0.20 plus noise-0.2 collision 0.10/min sep
  0.85, slow 0.05–0.15) and zero-noise mean drops to 0.84 vs control 0.99;
  noisy BC high-noise mean 0.12; no retune; frozen `drone-v0.1` untouched.
