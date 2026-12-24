# RFC 0046 — Minimal 2D drone world (world #2)

- **Status:** accepted; MVP core and first task/scaffold diagnostics implemented;
  minimal read-only viewer/replay player and human play recorder implemented
  (ADR 0099/ADR 0100); no benchmark freeze
- **Author:** FABLINE
- **Date:** 2026-12-04
- **Related:** ADR 0067, world card
  [`drone.md`](../worlds/drone.md), [testbed](../testbed.md),
  [coverage map](../coverage-map.md)
- **Predecessor:** factory line is closed at its current diagnostic boundary
  (ADR 0066); `factory-v0.19` remains the current benchmark

## Summary

Add a second, isolated world for continuous control, physics, partial
observability, multi-agent coordination, robustness, calibration, planning, and
offline data. The MVP is a **2D point-mass drone world** with continuous thrust,
drag, wind, battery, circular obstacles, waypoint targets, deterministic
fixed-step physics, and a portable replay record.

It is not a 3D simulator, a contact/manipulation engine, a photoreal renderer, or
a sim-to-real claim. It reuses FABLINE's five contracts, not the factory state.

## Why the factory world cannot answer this

The factory world is discrete, task-layer, and largely deterministic at the
action level. It cannot produce:

- continuous action/state trajectories with physics;
- underactuated or noisy dynamics;
- egocentric range/bearing sensor streams;
- actuator/sensor failure and physics-parameter shift;
- natural multi-agent formation/communication data.

A parallel world is justified because these are data-generating gaps, not more
factory content.

## Contracts

1. **World:** canonical `DroneState`; deterministic fixed-step transition.
2. **Observation:** global vector as the base; the local range/bearing adapter
   is derived, not canonical state.
3. **Action:** per-drone continuous thrust vector in `[-1, 1]^2`, clipped.
4. **Task:** target waypoint success, dense distance reward; later local-sensor
   navigation, multi-drone coverage, robustness, offline control.
5. **Evaluation:** seed + action replay, canonical state hash, compute cost.

## MVP scope

- 2D bounded plane; 1–64 drones; circular obstacles.
- State: tick, drones (id, position, velocity, battery, alive), targets,
  obstacles, wind, done, success, score.
- Physics: thrust acceleration, linear drag, constant wind, battery drain,
  bounds, obstacle collision.
- Episode: fixed `dt`, max steps, success when every live drone is within the
  target radius.
- Headless core: NumPy only; no renderer import.
- Replay: `DroneReplay` carries seed, per-step actions, metadata; replay
  reproduces the final state hash.
- Renderer: pure `render_state()` only; visual replay is a later client.

## Determinism and human data

- All randomness comes from `random.Random(seed)` on reset; no global RNG and no
  time-seeded behavior.
- Fixed timestep, ordered drone IDs, explicit state hash.
- `DroneReplay` is the human-data format: seed + config version + action log +
  metadata. A future play recorder writes the same record; the renderer never
  mutates state.
- Tests cover reset determinism, step determinism, interleaved-world isolation,
  replay, and read-only render state.

## Planned coverage

| Axis | Target |
|---|---|
| Continuous control | waypoint/hover, thrust limits |
| Temporal / world models | next-state, rollout error, delays |
| Partial observability | local range/bearing sensors, belief state |
| Multi-agent | coverage/formation, communication, failure |
| Robustness / OOD | wind, mass, drag, sensor shift |
| Uncertainty / calibration | noisy sensors, model error |
| Offline / imitation | flight logs, behavior shift |
| Planning | obstacle navigation, receding-horizon control |
| Efficiency | control-loop compute, sample cost |

## Phases and kill criteria

- **Phase 1 (this RFC):** core + smoke + replay + determinism tests.
- **Phase 2:** global-observation waypoint task and scripted/random baselines.
- **Phase 3:** local-sensor navigation and multi-drone coverage.
- **Phase 4:** robustness/offline tasks; renderer/human recording.

## Implementation status (2026-12-04)

- Phase 1: deterministic core, canonical hash, `DroneReplay`, smoke, and tests.
- Phase 2: global waypoint audit (0165) and BC/DAgger (0166); the learned
  baseline matches PD, so the global task is saturated.
- Phase 3 (first slice): 16-ray local sensor and obstacle-clearance audit (0167)
  passes its gates, but target-only PD is stronger (0.85 vs 0.70). It is a valid
  local-sensor scaffold, not yet a partial-observability discriminator.
- Phase 3 (blocked layout): `world.drone.blocked-waypoint.v1` (0168, ADR 0068)
  places a large obstacle on the route. Local potential reaches 1.00 success vs
  target-only PD 0.05, with zero local collisions; replay is exact. This is the
  first sensing-dependent drone task, but it is one fixed layout.
- Phase 3 (learned local): BC/DAgger on the blocked layout (0169) reaches 1.00
  success / 10.4665, matching the teacher; BC already saturates, so DAgger adds
  no gain.
- Phase 3 (spatial): the offset-gap wall (0170, ADR 0069) is a harder task:
  local 1.00 / 10.3715 vs target-only PD 0.15 / 1.6105. Full-data BC saturates.
- Phase 3 (data efficiency): with five teacher episodes, BC is 0.60 and two
  DAgger rounds ×5 recover 1.00 (0171). Limited-data BC is unstable, not a
  scaling law.
- Phase 3 (target search): the target offset is hidden beyond a 30-unit beacon
  (0172, ADR 0070). The search policy is 1.00 / 10.3715 and the target is hidden
  at reset on all seeds. A full-data BC pilot saturates; no separate method
  experiment was promoted.
- Phase 3 (randomized search): target y is random and the policy must sweep
  (0173, ADR 0071). Sweep is 1.00 / 10.3918; BC is 0.05 and DAgger recovers to
  1.00 (0174). A 4-frame stack lifts BC to 0.50 but still needs DAgger for 1.00
  (0175). A 12-step GRU reaches 0.70 BC with 20 teacher episodes and 1.00 with
  one DAgger round ×10 (0176). The GRU is fixed-window; full-episode recurrence
  is not proven necessary.
- Phase 4 (robustness): a wind-shift diagnostic (0177, ADR 0072) drops nominal
  GRU BC to 0.15; wind-aware BC reaches 0.85 and wind DAgger 1.00. This is one
  wind vector on one layout, not general robustness.
- Phase 4 (multi-wind): training on ±0.2/±0.4/±0.6 x-axis winds (0178,
  ADR 0073) reaches 0.925 on held-out x-axis magnitudes; the diagonal
  `(0.3, 0.3)` direction is 0.15/0.50. Adding diagonal training (0179) gives
  mixed BC (0.60 x-axis, 0.475 diagonal) but DAgger reaches 1.00 on both.
- Phase 4 (online recurrence): a true online hidden-state GRU (0180) is negative
  at the matched budget (BC 0.00, DAgger 0.45); the fixed-window GRU remains
  stronger. The line is closed at this representation/budget.
- Phase 3 (multi-agent): the two-drone, two-target search task (0181, ADR 0074)
  is a positive scripted task audit (sweep 1.00, targets hidden 20/20).
  Centralized joint BC/DAgger (0182) is positive (BC 0.50, DAgger 1.00). A
  one-shot scout/follower report channel (0183, RFC 0047/ADR 0075) is positive:
  report 1.00 vs no-report 0.00 with one message. There is no learned reporter,
  delay/noise, assignment, or drone-drone collision.
- Phase 4 (viewer/replay): a minimal optional read-only Pygame viewer and
  `DroneReplay` playback player are implemented (`fabline drone-render`,
  ADR 0099), with headless screenshot mode. `fabline drone-play` records
  single-drone human waypoint replays plus manifest/dataset card (ADR 0100).
- Formation convoy corridor: `world.drone.formation-convoy.v1` (0224,
  ADR 0108) adds four-drone rotating formation translation with task-layer
  formation-radius ≤11 and corridor ±20 constraints under canonical collision;
  formation teacher 1.00 / 0 collisions / 0 violations / min sep 9.43 /
  peak formation radius 8.85; independent collides 1.00/dies; generic
  separation-aware avoidance fails task (0.00 task, violations 1.00, world
  0.25); hover/random fail; all 9 gates pass; no learned baseline; frozen
  `drone-v0.1` untouched.
- Learned formation baseline: shared 17-feature local-view BC/DAgger (0225,
  ADR 0109) reaches 1.00 task/world success / 0 collisions / 0 formation and
  corridor violations / min sep 9.06 / peak formation radius 8.96 / score
  10.3714, matching teacher; local BC fails (0.05 task, 0.40 collisions); the
  20-feature phase-aware ablation also reaches 1.00 but adds no benefit (min
  sep 8.59); all 12 gates pass; frozen `drone-v0.1` untouched.
- Formation robustness: geometry-shift audit (0226, ADR 0110) is mixed; lane
  and formation-radius shifts stay 0.90–1.00 with zero collisions/violations,
  while travel-span shifts preserve collision safety (0 collisions, min sep
  ≥5.60) but break the formation-radius constraint (`wide_travel` task 0.50,
  `far_travel` 0.00, peaks 12.53/16.16); H6 fails (9/10 gates); frozen
  `drone-v0.1` untouched.
- Travel-span coverage: coverage DAgger (0227, ADR 0111) over four travel
  variants reaches 1.00 task/world success / 0 collisions / 0 violations / min
  sep ≥7.82 on all training variants and three held-out travel shapes
  (including extrapolated very-far); control travel mean 0.4833, coverage BC
  0.00; all 10 gates pass; frozen `drone-v0.1` untouched.
- Local observation noise: RFC 0052 adds deterministic Gaussian noise on 13
  continuous channels of the 17-feature local view. 0228 is mixed: clean DAgger
  1.00 at noise 0–0.02 → 0.00 at 0.20; noise-augmented 48-episode BC/DAgger
  partially recover max-noise task success (0.45/0.60 vs 0.00) but fail H7/H8
  all-level robust gates due collisions/violations (8/10 gates); frozen
  `drone-v0.1` untouched. 0229 tests 4-frame history filtering: negative/mixed;
  stack BC/DAgger max-noise task 0.30/0.60 vs single 0.60/0.70; stack formation
  violations 0.40–0.70; H3–H6 fail (4/8 gates); frozen `drone-v0.1` untouched.
  Actuation delay: RFC 0053 adds deterministic FIFO action delay; 0230 mixed
  (teacher 1.00 through delay25, breaks at30; local DAgger 1.00 through15,
  0.90/violations0.10 at20, fails25–30; local BC fails all; H6 fails, 8/9
  gates); frozen `drone-v0.1` untouched. Moving formation: `world.drone.moving-
  formation.v1` (0231, ADR 0115) combines RFC 0048 moving targets with
  formation convoy; teacher 1.00 / 0 collisions / 0 violations / min sep 9.94 /
  peak 9.88; independent collides 1.00; generic avoidance fails task; all 9
  gates pass; no learned baseline; frozen `drone-v0.1` untouched.
  Moving-formation local BC/DAgger (0232, ADR 0116) is positive: plain
  17-feature local DAgger 1.00 task/world / 0 collisions / 0 violations / min
  sep 9.90 / score 10.2617 matches teacher; local BC fails 0.00 success / 0.80
  collisions; 20-feature phase-aware ablation also 1.00 but no meaningful gain;
  all 12 gates pass; frozen `drone-v0.1` untouched.
  Moving-formation robustness (0233, ADR 0117) is mixed/negative: local DAgger
  preserves default/small-formation/slow-target at 1.00 but degrades on lane,
  travel, large-formation, fast/reverse/vertical target shifts (mean BC 0.0000
  vs DAgger 0.4091; H5–H8 fail, 7/11 gates); teacher 1.00 all, independent
  0.00/collisions 1.00 all; frozen `drone-v0.1` untouched.
  Moving-formation coverage DAgger (0234, ADR 0118) is positive: coverage 1.00
  on 14/15 variants and 0.95 on large_formation (0.05 formation violations, 0
  collisions), mean coverage 0.9967 vs control 0.4733 vs coverage BC 0.0233,
  all four held-out variants 1.00; all 13 gates pass; frozen `drone-v0.1`
  untouched.
  Moving-formation observation-noise robustness (0235, RFC 0052) is mixed:
  clean DAgger 1.00 at noise 0–0.02/0.10, 0.95 at 0.05, 0.50 at 0.20; noisy
  DAgger 0.75–0.80 with 0.15 collisions/0.10 violations all levels; noisy BC
  0.40–0.70 with violations up to 0.60; teacher 1.00/0 collisions/0
  violations; H5/H7/H8 fail (7/10 gates); frozen `drone-v0.1` untouched.
  Moving-formation actuation-delay sweep (0236, RFC 0053) is mixed: teacher
  1.00/0/0 through delay 20, 0.95 at 25, breaks at 30; local DAgger 0.95 at
  delay 0–3, 1.00 at 5, 0.95 at 8–10, 0.85 at 12, 0.75/0.20 collisions at 15,
  0.65/0.30 formation violations at 20 (peak 11.69), fails 25–30; local BC
  0.00/0.05; H6 fails (8/9 gates); frozen `drone-v0.1` untouched.
  Moving-formation delay-augmented DAgger (0237, RFC 0053) is positive: 1.00
  task/world / 0 collisions / 0 violations at every delay 0–20 including
  held-out {1,3,5,10,15}; robust mean 1.00 vs control 0.905 vs delayed BC 0.46;
  high-delay mean 1.00 vs control 0.80; fails 25–30; all 12 gates pass; frozen
  `drone-v0.1` untouched.
  Moving-formation wind robustness/wind-augmented DAgger (0238) is mixed:
  wind DAgger 1.00 task/world / 0 collisions / 0 violations on all nine
  variants (five x-axis training + four held-out y/diagonal winds); control all
  mean 0.7444 / nonzero 0.7250; wind BC 0.0222; H3 default control (0.90/0.10
  collisions) and H9 nonzero improvement (+0.275 < +0.30) fail (10/12 gates);
  frozen `drone-v0.1` untouched.
  Moving-formation velocity-aware observation extrapolation (0239) is negative
  for the feature gain: 17-feature local and 19-feature velocity-aware DAgger
  both mean 0.6125 on four unseen velocities (H7/H8 fail, 8/10 gates); frozen
  `drone-v0.1` untouched.
  Moving-formation extrapolation-velocity coverage DAgger (0240) is positive:
  15-variant coverage (11 base + four extrapolation velocities) reaches 1.00
  task/world / 0 collisions / 0 violations on all 9 evaluated variants
  including four fresh held-out velocities (min sep ≥6.94, peak ≤10.57) vs
  control extrapolation mean 0.6625 and coverage BC 0.0333; all 12 gates pass;
  frozen `drone-v0.1` untouched.
  Moving-formation noise-augmented extrapolation-velocity coverage DAgger (0241)
  is mixed: 8/11 gates pass (H5/H7/H8 fail); noisy coverage lifts high-noise
  mean success 0.00 → 0.88 and keeps default/fast at 1.00 across all noise
  levels, but vertical/reverse/slow held-out variants retain formation
  violations/collisions and clean transfer regresses (zero-noise mean 0.84 vs
  control 0.99); noisy BC 0.12 at high noise; frozen `drone-v0.1` untouched.
  Action-conditioned control-dynamics prediction (0242) is a positive task
  audit (7/7 gates): 42 state + 40 action = 82 input features predict 42 state
  features 5 ticks ahead; linear test MSE 0.000164 vs copy 0.000896 and cosine
  0.999780 vs 0.998745, action sensitivity 0.009892; linear-saturated
  in-distribution, MLP weaker (MSE 0.0327); shift linear MAE/cosine beat copy
  but MSE tied/slightly worse; replay exact; frozen `drone-v0.1` untouched.
  Offline recovery-flight-log control (0243) is positive (10/10 gates):
  teacher labels on trajectories perturbed at levels `{0,0.5,1.0,1.5}`
  (30 episodes, 63,736 rows, zero student queries) reach 1.00 task/world / 0
  collisions / 0 violations / min sep 9.45 / score 10.2619 vs teacher 10.2618;
  clean log BC 0.00 and row-matched clean BC 0.35; replay exact; frozen
  `drone-v0.1` untouched.
  Offline recovery-flight-log velocity coverage (0244) is mixed: recovery-log
  BC lifts 9-variant mean success from clean 0.0222 / matched 0.0000 to 0.5333
  and default to 0.95, but hard heldout variants remain unsafe (fast 0.15/0.85
  collisions, vertical 0.45 task / 1.00 world with 0.25 formation + 0.50
  corridor, reverse 0.05/0.20 collisions/0.50 formation; default 0.05
  collisions); H5/H6 fail, 8/10 gates; frozen `drone-v0.1` untouched.
  At 2× offline recovery budget (0245), recovery mean rises 0.5333 → 0.9000
  (clean 0.0111, matched 0.0000; extrap 0.8875, held-out 0.8875), six variants
  reach 1.00, held-out vertical 0.95 with 0.05 corridor violation, and reverse
  variants remain 0.55/0.60 with collisions/formation/timeouts (min sep
  0.96/1.09); H5/H6 fail, 8/10 gates; frozen `drone-v0.1` untouched.
  Reverse-weighted 2× offline recovery coverage (0246) is negative/mixed:
  weighting the two reverse training variants 3× drops recovery mean to 0.6111
  (below 0245 uniform 0.9000), with fast/vertical 0.60, extrap_reverse_fast
  0.10 (0.90 collisions), heldout_reverse 0.00 (1.00 collisions); only
  default/very-slow/slow-mid 1.00; clean/matched 0.0000; H5/H6 fail, 8/10 gates;
  frozen `drone-v0.1` untouched.
  Combined geometry and sensor-range coverage for crossing-swap (0247) is
  positive (10/10 gates): one local-view DAgger policy across 6 geometries × 5
  ranges reaches mean 0.9833 over the 6×3 eval grid (all combos ≥0.95, zero
  violations, min sep ≥8.64; range-mismatch 0.9875) vs default/range60 control
  0.3583 (range-mismatch 0.0542) and augmented BC 0.2306; closes item 55;
  replay exact; frozen `drone-v0.1` untouched.
  Event-focused nonlinear control-dynamics prediction (0248) is **mixed**:
  9/11 gates pass (H7/H8 fail); event-rich in-distribution event hybrid test
  MSE 0.009772 vs linear 0.151789 / copy 0.246273 (event 0.020339 vs 0.241844;
  non-event 0.000237 vs copy 0.001569); unseen-wind shift overall 0.038182
  beats copy 0.248080 / linear 0.155465 but event ratio 0.314× misses 0.25×;
  unseen-speed shift 0.107962 beats copy 0.129347 but loses to linear 0.091665
  and non-event degrades to 0.087028; replay exact; frozen `drone-v0.1`
  untouched.
- No benchmark freeze.

Kill or rescope if:

- scripted and learned baselines do not separate on the first task;
- physics quirks dominate results;
- replay/hash is not exact;
- the world becomes 3D/contact/photoreal scope by accident.

## Non-goals

- Full 3D, attitude dynamics, contact, manipulation.
- Photoreal rendering, multiplayer, progression.
- Sim-to-real claims.
- A benchmark freeze before a stable task and baseline.

## Do not

- Mix drone and factory benchmark scores.
- Add the drone world to the frozen factory ladder.
- Let the renderer or human recorder mutate canonical state.
- Add neural methods before scripted and random baselines.
