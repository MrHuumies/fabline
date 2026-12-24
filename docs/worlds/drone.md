# World card — 2D drone world

- **World ID:** `drone`
- **Version:** 0.1.0
- **Status:** MVP deterministic core + waypoint task (0165) + BC/DAgger
  baseline (0166) + local range/obstacle audit (0167) + blocked-waypoint task
  (0168) + blocked-waypoint BC/DAgger (0169) + offset-gap task (0170) +
  limited-data gap BC/DAgger (0171) + target-search task (0172) +
  randomized-target search/BC (0173/0174) + frame-stack search BC (0175) + GRU
  search BC (0176) + wind robustness (0177) + multi-wind generalization (0178) +
  multi-direction wind training (0179) + true online GRU (0180) + two-target
  search (0181) + joint two-target BC/DAgger (0182) + scout/follower report
  (0183) + report receiver BC/DAgger (0184) + partial-coordinate report (0185) +
  learned partial receiver (0186) + noisy partial-coordinate report (0187) +
  learned noisy receiver negative (0188) + fixed-window GRU noisy receiver
  positive (0189) + moving-target delayed report (0190) + learned moving-target
  receiver saturated (0191) + flat delay sweep (0192) + fast delay-sensitive
  regime (0193) + learned long-delay receiver mixed (0194) + bouncing-target
  delayed report (0195) + learned bouncing receiver saturated (0196) + bouncing
  speed sweep (0197) + cross-speed learned receiver negative (0198) + multi-speed
  learned receiver mixed (0199) + dense-speed learned receiver positive (0200) +
  bouncing delay × speed grid (0201) + cost-aware report precision (0202) +
  noisy partial-observation report precision (0203) + geometry-leak audit and
  leak-free noise sweep (0204) + leak-free threshold sweep and calibration
  audit (0205) + validation-size and full-cutoff calibration (0206) +
  crossing-swap separation task (0207) + learned separation baseline (0208) +
  geometry-shift robustness (0209) + geometry-coverage DAgger recovery (0210) +
  factored local-observation separation policy (0211) + local-policy geometry
  robustness (0212) + local sensor-range sweep and transfer (0213) +
  range-augmented local DAgger (0214) + separation-threshold margin sweep
  (0215) + opt-in canonical collision-swap task (0216) + collision-radius
  safety-margin sweep (0217) + four-drone canonical collision crossing task
  (0218) + mixed/negative shared local BC/DAgger on four-drone crossing
  (0219) + settle-aware four-drone corridor-swap canonical collision task
  (0220) + shared local BC/DAgger corridor baseline with robust settle-7
  teacher (0221) + mixed corridor geometry robustness (0222) + mixed corridor
  geometry-coverage DAgger (0223) + formation-convoy corridor task audit
  (0224) + shared local-view formation-convoy BC/DAgger baseline (0225) +
  mixed formation geometry robustness (0226) + positive travel-span coverage
  recovery (0227) + mixed local observation-noise robustness (0228) + negative
  noise-history filtering (0229) + mixed actuation-delay contract/sweep (0230) +
  moving-formation convoy task audit (0231) +
  shared local-view moving-formation BC/DAgger baseline (0232) +
  mixed moving-formation geometry/target-velocity robustness (0233) +
  positive moving-formation geometry/target-velocity coverage DAgger (0234) +
  mixed moving-formation local observation-noise robustness (0235) +
  mixed moving-formation actuation-delay sweep (0236) +
  positive moving-formation delay-augmented DAgger (0237) +
  mixed moving-formation wind robustness and wind-augmented DAgger (0238) +
  negative moving-formation velocity-aware observation extrapolation (0239) +
  positive moving-formation extrapolation-velocity coverage DAgger (0240) +
  mixed moving-formation noise-augmented extrapolation-velocity coverage
  DAgger (0241) +
  positive action-conditioned control-dynamics prediction task audit (0242) +
  positive offline recovery-flight-log control (0243) +
  mixed offline recovery-flight-log velocity coverage (0244) +
  mixed 2×-budget offline recovery-flight-log velocity coverage (0245) +
  negative/mixed reverse-weighted offline recovery velocity coverage (0246) +
  positive combined geometry and sensor-range coverage DAgger for crossing-swap
  (0247) +
  mixed event-focused nonlinear control-dynamics prediction task audit (0248) +
  first-benchmark scope `drone-v0.1` (RFC 0051/ADR 0098) + benchmark
  package/runner/expected summary (ADR 0101; revised task-validity gates and
  fresh test seeds ADR 0102; **frozen 2026-12-16 ADR 0103**) + minimal
  read-only viewer/replay player (ADR 0099) + human play recorder (ADR 0100);
  first frozen drone benchmark `drone-v0.1` + second frozen drone benchmark
  `drone-v0.2` (RFC 0054/ADR 0133/0134; formal fresh block passes all nine
  reference gates; **frozen 2026-12-25**, tag `drone-v0.2`)
- **RFC:** [`0046-drone-world.md`](../rfcs/0046-drone-world.md),
  [`0051-drone-benchmark-v0.1.md`](../rfcs/0051-drone-benchmark-v0.1.md)
- **ADR:** [`0067-drone-world-mvp.md`](../decisions/0067-drone-world-mvp.md),
  [`0098-drone-benchmark-scope.md`](../decisions/0098-drone-benchmark-scope.md),
  [`0099-drone-renderer.md`](../decisions/0099-drone-renderer.md),
  [`0100-drone-human-recorder.md`](../decisions/0100-drone-human-recorder.md),
  [`0101-drone-benchmark-package.md`](../decisions/0101-drone-benchmark-package.md),
  [`0102-drone-v01-revision.md`](../decisions/0102-drone-v01-revision.md),
  [`0103-drone-v01-freeze.md`](../decisions/0103-drone-v01-freeze.md),
  [`0104-drone-corridor-swap.md`](../decisions/0104-drone-corridor-swap.md),
  [`0105-drone-corridor-swap-local-bc.md`](../decisions/0105-drone-corridor-swap-local-bc.md),
  [`0106-drone-corridor-swap-robustness.md`](../decisions/0106-drone-corridor-swap-robustness.md),
  [`0107-drone-corridor-swap-coverage.md`](../decisions/0107-drone-corridor-swap-coverage.md),
  [`0108-drone-formation-convoy.md`](../decisions/0108-drone-formation-convoy.md),
  [`0109-drone-formation-convoy-local-bc.md`](../decisions/0109-drone-formation-convoy-local-bc.md),
  [`0110-drone-formation-convoy-robustness.md`](../decisions/0110-drone-formation-convoy-robustness.md),
  [`0111-drone-formation-convoy-coverage.md`](../decisions/0111-drone-formation-convoy-coverage.md),
  [`0112-drone-formation-convoy-noise.md`](../decisions/0112-drone-formation-convoy-noise.md),
  [`0113-drone-formation-convoy-noise-history.md`](../decisions/0113-drone-formation-convoy-noise-history.md),
  [`0114-drone-formation-convoy-delay.md`](../decisions/0114-drone-formation-convoy-delay.md),
  [`0115-drone-moving-formation.md`](../decisions/0115-drone-moving-formation.md),
  [`0116-drone-moving-formation-local-bc.md`](../decisions/0116-drone-moving-formation-local-bc.md),
  [`0117-drone-moving-formation-robustness.md`](../decisions/0117-drone-moving-formation-robustness.md),
  [`0118-drone-moving-formation-coverage.md`](../decisions/0118-drone-moving-formation-coverage.md),
  [`0119-drone-moving-formation-noise.md`](../decisions/0119-drone-moving-formation-noise.md),
  [`0120-drone-moving-formation-delay.md`](../decisions/0120-drone-moving-formation-delay.md),
  [`0121-drone-moving-formation-delay-coverage.md`](../decisions/0121-drone-moving-formation-delay-coverage.md),
  [`0122-drone-moving-formation-wind.md`](../decisions/0122-drone-moving-formation-wind.md),
  [`0123-drone-moving-formation-velocity.md`](../decisions/0123-drone-moving-formation-velocity.md),
  [`0124-drone-moving-formation-velocity-coverage.md`](../decisions/0124-drone-moving-formation-velocity-coverage.md),
  [`0125-drone-moving-formation-noise-coverage.md`](../decisions/0125-drone-moving-formation-noise-coverage.md),
  [`0126-drone-control-dynamics.md`](../decisions/0126-drone-control-dynamics.md),
  [`0127-drone-moving-formation-flight-log.md`](../decisions/0127-drone-moving-formation-flight-log.md),
  [`0128-drone-moving-formation-flight-log-coverage.md`](../decisions/0128-drone-moving-formation-flight-log-coverage.md),
  [`0129-drone-moving-formation-flight-log-coverage-scale.md`](../decisions/0129-drone-moving-formation-flight-log-coverage-scale.md),
  [`0130-drone-moving-formation-flight-log-coverage-reverse.md`](../decisions/0130-drone-moving-formation-flight-log-coverage-reverse.md),
  [`0131-drone-crossing-swap-geometry-range.md`](../decisions/0131-drone-crossing-swap-geometry-range.md),
  [`0132-drone-event-dynamics.md`](../decisions/0132-drone-event-dynamics.md),
  [`0133-drone-benchmark-v0.2.md`](../decisions/0133-drone-benchmark-v0.2.md),
  [`0134-drone-v0.2-freeze.md`](../decisions/0134-drone-v0.2-freeze.md)
- **Related:** [testbed](../testbed.md), [coverage map](../coverage-map.md),
  [HTML overview](drone.html)

## What it is

A minimal 2D point-mass drone world for continuous control, physics, partial
observability, multi-agent coordination, robustness, calibration, planning, and
offline data. It is a parallel world, not a factory benchmark.

## Canonical state

`DroneState` includes:

- seed, tick, width, height;
- ordered drones: id, position, velocity, battery, alive;
- targets: one waypoint per drone;
- target velocities: optional constant-velocity field; empty for static tasks,
  included in the canonical hash only when non-empty;
- circular obstacles;
- wind;
- done, success, score.

`state_hash()` is the canonical hash. `render_state()` is a read-only projection.

## Action and observation

- **Action:** per-drone continuous thrust vector in `[-1, 1]^2`, clipped.
- **Observation (MVP):** global vector: tick/score, per-drone position,
  velocity, battery, alive, target offset, wind.
- **Local observation (0167):** the same 12-feature global vector plus 16
  normalized range rays; adapter only, not canonical state.
- **Obstacles:** circular; spawn `obstacle_clearance` keeps them away from
  drones and targets.
- **Collision (opt-in, 0216):** `DroneConfig.drone_collision_radius > 0`
  marks colliding alive drone pairs dead (`alive=False`, zero velocity) after
  movement; default `0.0` preserves existing behavior/hashes.
- **Success:** every live drone within the target radius.
- **Reward:** distance improvement plus a success bonus.

## Determinism

- All randomness from `random.Random(seed)` on reset.
- Fixed timestep; ordered drone IDs; no global RNG or wall clock.
- Same seed + action log + config gives the same state hash.
- Tests cover reset/step determinism, obstacle-clearance determinism,
  interleaved-world isolation, replay, ray geometry, and read-only render state.

## Replay and human data

`DroneReplay` carries:

- world/version, seed;
- per-step joint thrust actions;
- metadata (source, operator, policy, notes; optional `world_config` for the
  generic replay viewer).

A minimal read-only Pygame viewer and `DroneReplay` playback player are
implemented (`fabline drone-render`, ADR 0099). The viewer reads
`render_state()` and never mutates state; replay playback reconstructs its own
`DroneWorld` from seed/config/actions. `fabline drone-play` records
single-drone arrow-key waypoint human replays as `DroneReplay` JSON plus
`manifest.json` and `dataset_card.md` (ADR 0100), validating the final state
hash and storing `world_config` in metadata. Task layouts are task-layer
content; 0168 stores its layout in replay metadata. The replay format is the
contract for human demonstrations.

## First task — global waypoint (0165)

PD reaches 1.00 success / 10.3105 score in 364.6 steps; BC 0.90 / 9.2723;
two DAgger rounds 1.00 / 10.31046 / 366.1, matching PD; hover/random fail every
seed; replay hashes match. The learned baseline saturates the task. See
[`tasks/drone-waypoint.md`](../tasks/drone-waypoint.md).

## Second task — local range/bearing (0167)

Six circular obstacles and a 16-ray local sensor. Local potential reaches 0.70
success / 7.2991, close to the obstacle-aware global potential 0.75 / 7.7867;
hover/random fail and replay is exact. **But target-only PD still reaches 0.85**,
so this is a valid local-sensor scaffold, not yet a partial-observability
discriminator. There is no learned local policy. See
[`tasks/drone-local-waypoint.md`](../tasks/drone-local-waypoint.md).

## Third task — blocked waypoint (0168)

One large circular obstacle sits on the direct route. Target-only PD reaches only
0.05 success and collides on 0.95 of seeds; the 16-ray local potential controller
reaches 1.00 success with zero collisions. This is the first sensing-dependent
drone task. BC from the teacher also reaches 1.00 / 10.4665 / 526.2, and two
DAgger rounds do not improve it (1.00 / 10.4665 / 546.1): the fixed layout is
saturated for this method. See
[`tasks/drone-blocked-waypoint.md`](../tasks/drone-blocked-waypoint.md).

## Fourth task — offset-gap wall (0170)

A vertical wall with a gap below the target line. Local potential must find the
opening and climb back; it reaches 1.00 success / 10.3715 / 425.6 with zero
collisions, while target-only PD reaches only 0.15 / 1.6105 and collides on 0.85
of seeds. Full-data BC saturates, but with only five teacher episodes BC is
0.60 and two DAgger rounds ×5 recover 1.00 / 10.3715 (0171). See
[`tasks/drone-gap-waypoint.md`](../tasks/drone-gap-waypoint.md).

## Fifth task — target search (0172)

The target offset is zeroed outside a 30-unit beacon range. An observation-only
search policy moves toward a virtual point until the target appears, then
switches to target attraction. It reaches 1.00 success / 10.3715 / 414.1 with
zero collisions; the target is hidden at reset on all seeds. Privileged PD is a
comparison only. A full-data BC pilot saturates, so this is a POMDP diagnostic,
not a method challenge. See
[`tasks/drone-target-search.md`](../tasks/drone-target-search.md).

## Sixth task — randomized-target search (0173/0174)

The target y is random in [20,80] and hidden beyond 30 units. The observation-
limited sweep policy reaches 1.00 / 10.3918 / 483.8; the target is hidden at
reset on all seeds. Feedforward BC fails at 0.05, while two DAgger rounds ×50
recover 1.00 / 10.3918 / 480.5. A 4-frame stack raises BC to 0.50 but still
needs DAgger to reach 1.00 (0175). A 12-step GRU reaches 0.70 BC with 20 teacher
episodes and 1.00 with one DAgger round ×10 (0176). The GRU is fixed-window, not
a full-episode hidden-state policy. A wind shift `(0.4, 0)` drops nominal GRU BC
to 0.15; wind-aware BC reaches 0.85 and wind DAgger 1.00 (0177). Multi-wind
training on ±0.2/±0.4/±0.6 reaches 0.925 on held-out x-axis magnitudes, but the
diagonal `(0.3, 0.3)` direction remains a challenge (0.15/0.50; 0178).
Multi-direction training raises diagonal BC to 0.475 but drops x-axis BC to
0.60; DAgger reaches 1.00 on both (0179). A true online hidden-state GRU is
negative at the matched budget (BC 0.00, DAgger 0.45); fixed-window remains
stronger (0180). See
[`tasks/drone-random-search.md`](../tasks/drone-random-search.md).

## Seventh task — two-target search (0181)

Two drones must each find their own hidden target through the shared gap. A
scripted multi-drone sweep reaches 1.00 / 10.3881 / 594.0 with zero collisions;
hover/random/PD fail. This is a task audit only: the scripted policy is
independent per drone, with no communication, assignment, or drone-drone
collision. A centralized joint MLP reaches 0.50 BC and 1.00 with two DAgger
rounds ×50 (0182). See
[`tasks/drone-multitarget-search.md`](../tasks/drone-multitarget-search.md).

## Eighth task — scout/follower report (0183)

One scout sees the shared target; one blind follower receives a single target-
position report. With the report, both reach the target (1.00 / 10.3700 /
448.6, one report); without it, the follower fails (0.00). A learned receiver
also reaches 1.00 (0184); it is saturated. This is a one-message communication
contract, not a general protocol; there is no learned reporter. See
[`tasks/drone-scout-report.md`](../tasks/drone-scout-report.md).

## Ninth task — partial-coordinate report (0185/0186)

The scout reports only the target x; the blind follower sweeps the y line at
that x. Partial report reaches 1.00 / 10.3730 / 1380.4 with one message; no
report fails at 0.00. A feed-forward receiver fails with BC (0.00) but recovers
to 1.00 / 10.3730 / 1413.4 with two DAgger rounds (0186), matching the teacher.
The receiver is learned; the reporter is still scripted. See
[`tasks/drone-partial-report.md`](../tasks/drone-partial-report.md).

## Tenth task — noisy partial-coordinate report (0187)

The target-x report is corrupted by `uniform(-1.8, +1.8)`. A single-line search
drops to 0.65 success / 6.8549 / 3001.9; a three-line band search at
`report_x ± 1.8` recovers 1.00 / 10.3734 / 1067.6. No report fails at 0.00.
A feed-forward learned receiver is mixed: BC 0.55, three DAgger rounds 0.70,
far from the band teacher (0188). A 12-step fixed-window GRU receiver reaches
BC 0.20 and DAgger 1.00 / 10.3735 / 1518.7, matching the teacher (0189); history
resolves the phase ambiguity. The receiver is scripted in 0187, the noise is one
bounded uniform model, and delay is deferred because the target is static. See
[`tasks/drone-noisy-partial-report.md`](../tasks/drone-noisy-partial-report.md).

## Eleventh task — moving-target delayed report (0190)

A constant-velocity target starts at `(62, 50)` and moves with `(0.8, 0)`; the
scout sends one position report, delivered 30 steps late. A lead receiver
predicts the current target and reaches 1.00 / 10.2704 / 926.0; a naive
stale-point receiver scores 0.00; no report fails. Target velocity is an optional
canonical field; static tasks keep their hashes. A feed-forward receiver with the
report, elapsed time, and target velocity reaches BC 1.00, matching the lead
(0191); BC saturates. A delay sweep over 0–90 steps is flat in the standard
regime: lead 1.00 and naive 0.00 at every delay (0192). In the fast regime
(velocity 1.8, 600 steps), lead falls 1.00 → 0.95 → 0.60 → 0.45 at delays
0/30/60/90 (0193), so delay matters when the interception budget is tight. A
learned receiver trained at delay 90 reaches DAgger 0.80/0.50 at delays 60/90,
beating the scripted lead (0.60/0.45); H1 in 0194 was mis-specified, so the
experiment is formally mixed (0194). See
[`tasks/drone-moving-report.md`](../tasks/drone-moving-report.md).

## Twelfth task — bouncing-target delayed report (0195)

A target starts at `(98, 50)`, moves at `(0.6, 0)`, bounces at the right
boundary, and is moving left when the scout reports its position **and
velocity**. Lead 1.00 / 10.4666 / 351.6; a stale receiver that assumes the
initial velocity fails (0.00 / 1.57 final distance), as do naive and no report.
No obstacles; controller normalized with `kp=1.0`. A feed-forward receiver
trained on the 31-feature observation reaches BC 1.00, slightly faster than the
teacher (343.3 vs 351.6 steps); BC saturates (0196). A speed sweep (0.2–1.0)
shows stale velocity works at 0.2/0.4, drops to 0.35 at 0.5, and fails at 0.6+;
lead stays 1.00 throughout (0197). A receiver trained at 0.6 gets 1.00 there
but 0.00–0.20 at other speeds; cross-speed generalization fails (0198).
Multi-speed training reaches 1.00 at all train speeds and 0.7/0.9 but fails at
held-out 0.3 (0199). Dense 0.1-grid training reaches DAgger 1.00 at all 17 eval
speeds on fresh seeds; BC 0.90–1.00; all gates pass (0200). The delay × speed
grid (0.2–1.0 × 0–60) is lead 1.00 in 24/25 cells, with 0.85 only at speed
1.0/delay 60; stale is 1.00 at 0.2/0.4 and 0.00 at 0.6+; naive degrades at
speed 0.2 with delay (1.00→0.70) (0201). See
[`tasks/drone-bouncing-report.md`](../tasks/drone-bouncing-report.md).

## Thirteenth task — cost-aware report precision (0202)

The scout chooses between a cheap position-only report (cost 1) and a costly
position+velocity report (cost 3). Far-start targets need position only;
near-boundary targets bounce before reporting and need velocity. Oracle and
learned reporter both reach 1.00 / net 8.3665 / cost 2.00; always-state is
1.00 / 7.3665 / cost 3.00; always-position is 0.50 / 4.3631. See
[`tasks/drone-report-precision.md`](../tasks/drone-report-precision.md).

## Fourteenth task — noisy partial-observation report precision (0203)

The reporter makes the same position-only (cost 1) vs state (cost 3) choice
from a noisy, position-only decision view (no direct velocity; ±1.0 target x/y
noise; starts 60/96/98/99 split 50/50 pre/post-bounce). The cost-aware learned
reporter (state iff predicted post-bounce probability ≥ 0.20) reaches 1.00 /
net 8.3126 / cost 2.10; oracle is 8.4126 / 2.00, always-state 7.4126 / 3.00,
always-position 4.4080 / success 0.50. All ten gates pass. The 0204 audit
shows the 25-feature view leaks target position via scout state at fixed report
range: at noise 10.0 both full and scout-only (no target x/y) score 8.3126,
while the leak-free 3-feature view scores 7.1115 (success 0.90), below
always-state. Leak-free net falls from 8.1126 at noise ≤1.0 to 6.9112 at noise
12.0 (success 1.00 → 0.85). All twelve 0204 gates pass. The 0205 threshold
sweep finds no single threshold spans noise: at noise 0 threshold 0.3 matches
oracle 8.4126 / success 1.00 while 0.05 is 7.9126; at noise 12 threshold 0.05
is 7.5121 / success 0.95 while 0.3 is 7.0112. Validation calibration on 16
seeds helps high noise (+0.40/+0.60 over fixed 0.20) but loses 0.70 net at
noise 1–2; all twelve 0205 gates pass. The 0206 validation calibration on fresh
test seeds shows N=256 full-cutoff never regresses vs fixed 0.20, matches
oracle at noise 0 (8.4059), gains +0.40/+0.80 at noise 10/12, and averages
8.0345 vs 7.8342; worst-noise net is 7.9059 vs 7.1048 for N=16. All twelve
0206 gates pass. See
[`tasks/drone-noisy-report-precision.md`](../tasks/drone-noisy-report-precision.md).

## Fifteenth task — crossing-swap separation (0207)

Two drones swap positions on a seeded horizontal lane; a task-layer
minimum-separation check (8 units) fails head-on passes. Separation-aware PD
(repulsion + right-hand side force) reaches task success 1.00 with 0
violations and min separation 9.94; independent PD reaches world success 1.00
but violates in 1.00 of episodes (task success 0.00, min separation 0.005);
hover and random fail. All ten 0207 gates pass; replay exact; task-layer only
at 0207 (opt-in canonical collision was added later in 0216; radius sweep
0217). The 0208 learned baseline clones the separation-aware
teacher with a centralized MLP: BC is weak (task success 0.10, violations
0.55, min sep 0.01), while two DAgger rounds reach 0.95 task success, 0.00
violations, min sep 9.90, score 9.9476, 368.8 steps (teacher 1.00 / 0.00 /
9.94 / 10.4491 / 291.3). All nine 0208 gates pass; replay exact. The 0209
geometry-shift robustness audit evaluates the DAgger policy on fresh seeds
130150–130169: interior shifts (default/narrow/wide/far) reach 0.90 success /
0 violations, boundary lanes drop to 0.55/0.40 with 0 violations and longer
episodes, teacher stays 1.00 throughout, and BC is 0.00–0.30. All nine 0209
gates pass; replay exact. The 0210 geometry-coverage DAgger trains across all
six variants (48 teacher + 2 × 48 episodes; 90,360 rows) and reaches 1.00 task
success / 0 violations on every variant (min sep 8.85–10.25, 299–323 steps),
while coverage BC remains 0.10–0.35. All ten 0210 gates pass; replay exact.
The 0211 factored local-observation policy uses 11 features per drone (own
state, target relative, other relative masked outside 60 + flag) with shared
per-drone MLP: local BC 0.65 success / 0.35 violations / min sep 1.50; local
DAgger round 1 0.95, round 2 0.90 / 0 violations / min sep 9.77 / score 9.4460
vs teacher 1.00 / 0 / 9.94 / 10.4491. All eleven 0211 gates pass; replay exact.
The 0212 local-policy geometry audit shows default-trained local DAgger
generalizes without coverage training: 0.90 default, 0.95 narrow, 0.90/0.85
edge lanes, 1.00 wide/far, all 0 violations and min sep ≥8.72, vs centralized
control 0.55/0.40 on edge lanes. All ten 0212 gates pass; replay exact. The
0213 sensor-range sweep shows retrained local DAgger succeeds (0.95–1.00 / 0
violations) at every range 20–100, while the range-60 policy transfers badly:
0.00 / 1.00 violations at range 20, 0.90 / 0.10 at 40, 0.95 at 60, 0.35 at
80/100. All eight 0213 gates pass; replay exact. The 0214 range-augmented
local DAgger trains one policy across all five masks and reaches 1.00 task
success / 0 violations / min sep 9.87–10.16 at every mask, while the range-60
control transfers at 0.00 (range 20) and 0.20 (80/100). All nine 0214 gates
pass; replay exact. The 0215 separation-threshold sweep shows threshold 8 has
~1.6–1.8 margin: teacher 1.00 / local DAgger 0.85 (min sep 9.80/9.64);
threshold 10 drops to 0.85/0.65, threshold 12 to 0.20/0.00; independent fails
every threshold. All nine 0215 gates pass; replay exact. See
[`tasks/drone-crossing-swap.md`](../tasks/drone-crossing-swap.md).

## Sixteenth task — canonical collision-swap (0216)

Adds opt-in canonical drone–drone collision (`DroneConfig.drone_collision_radius`,
default 0.0). With radius 1.0, independent head-on PD collides in 1.00 of
episodes and dies (task 0.00, world 0.00, min sep 0.18); separation-aware PD
reaches 1.00 task success / 0 collisions / min sep 9.94 / 291.3 steps; hover
and random fail. All seven 0216 gates pass; replay exact; default-config
behavior and hashes unchanged. See
[`tasks/drone-collision-swap.md`](../tasks/drone-collision-swap.md).

The 0217 collision-radius sweep over `(0.25, 0.5, 1, 2, 5, 8, 10, 12)` shows
independent PD collides 1.00 at every radius ≥0.5 (0.65 at 0.25), while the
teacher and local DAgger stay at 1.00/0.90 task success with 0 collisions
through radius 8 (min sep 9.93/9.74), drop at radius 10 to 0.95/0.80
(collisions 0.05/0.10), and break at radius 12 (0.10/0.00 success, 0.90/0.90
collisions). Local BC world success is 0.75 with 0.20–0.25 collisions at radii
2–10. All nine 0217 gates pass; replay exact; no benchmark freeze.

## Seventeenth task — four-drone canonical collision crossing (0218)

Four drones start on a seeded circle around a common center and swap to
antipodal targets; canonical collision radius 1.0 makes independent PD collide
and die in 1.00 of episodes (task/world 0.00, min pairwise sep 0.31, 99.5
steps). An all-pairs separation-aware policy (repulsion 3.0, side gain 4.0,
avoid radius 35) reaches 1.00 task/world success / 0 collisions / min sep 7.81
/ 342.9 steps / 10.3433 score; hover and random fail (random collides in 0.05
of episodes). Fresh formal seeds 200150–200169; all seven 0218 gates pass;
replay exact; no benchmark freeze. See
[`tasks/drone-collision-crossing.md`](../tasks/drone-collision-crossing.md).

A shared 17-feature local-view learner on the four-drone crossing (0219) is
**mixed/negative**: under canonical collision training/evaluation on fresh
seeds 220150–220169, local BC reaches 0.15 task success with 0.15 collisions
(min sep 0.76, score 1.5550), while two DAgger rounds reach 0.75 task success
/ 0.00 collisions / min sep 5.96 / score 7.8423 / 655.4 steps; teacher is 0.95
success / 0 collisions / min sep 7.79 / score 9.8477 (seed 220162 ends at mean
final distance 1.1521 without colliding). H3 (BC collisions), H4 (DAgger
success 0.75 < 0.80), and H7 (score < 0.85×teacher) fail; 8 of 11 gates pass.
Replay exact; no gates lowered; no retuning; no benchmark freeze.

## Eighteenth task — four-drone corridor swap (0220)

Four drones on one seeded horizontal lane swap left/right pairs across the
corridor; canonical collision radius 1.0 makes independent PD collide in 1.00
of fresh seeds 250150–250169 (task/world 0.00, min sep 0.003, 136.7 steps). A
settle-aware all-pairs separation-aware teacher (`avoid_radius=25`,
`repulsion=4.0`, `side_gain=4.0`, `settle_radius=5.0`) reaches 1.00 task/world
success / 0 collisions / min sep 7.62 / mean min sep 9.33 / 486.1 steps /
10.4237 score; hover and random fail (random collisions 0.05). The settle
radius disables mutual avoidance within 5 units of own target while moving
drones still avoid settled drones, resolving the 0218/0219 parked-neighbor
settling artifact. All seven 0220 gates pass; replay exact; frozen `drone-v0.1`
is untouched; no benchmark freeze. See
[`tasks/drone-corridor-swap.md`](../tasks/drone-corridor-swap.md).

0221 tests shared 17-feature local-view BC/DAgger on a fresh formal seed block
270150–270169 with a robust settle-7 teacher (validation seed 260165 exposed a
rare settle-5 deadlock; settle 6–10 was robust over 200 validation seeds).
Teacher and local DAgger both reach 1.00 task/world success / 0 collisions /
min separation 6.97 / score 10.4181–10.4183 (DAgger 440.0 steps vs teacher
436.0); local BC fails (0.00 success / 1.00 collisions / min sep 0.086). All
eleven 0221 gates pass; replay exact; frozen `drone-v0.1` remains untouched;
no benchmark freeze.

0222 tests that default-geometry local DAgger policy on six fixed geometry
variants over fresh seeds 290150–290169. Interior shifts (`narrow_lane`,
`wide_x`, `far_start`) and `default` / `edge_lane_low` are 1.00 success with
zero collisions; `edge_lane_high` drops to 0.85 (0 collisions, min sep 6.79,
625.7 steps). Safety holds on every variant (0 collisions, min sep ≥4.57) and
independent PD fails all (0.00 / collisions 1.00); local BC mean success
0.0083. However, H5 fails: mean edge success 0.925 vs interior 1.00 (gap
0.075) misses `mean edge ≤0.90` and `≥ +0.10`. Eight of nine gates pass;
`positive = false`; mixed result, not retuned on formal seeds; replay exact
(seed 290150, 472 actions). Frozen `drone-v0.1` remains untouched; no
benchmark freeze.

0223 trains shared local-view DAgger across those six corridor variants
(48 teacher + 2 × 48 DAgger episodes, 17 features, sensor range 60, hidden
64×64, teacher settle radius 7, collision radius 1) and compares it with a
default-only control on fresh seeds 310150–310169, including three held-out
geometry shifts (`heldout_lane_low`, `heldout_lane_high`, `heldout_compact_x`).
Coverage DAgger reaches 1.00 task/world success on all six training variants
and both lane held-outs; `edge_lane_high` rises from control 0.60 to 1.00, and
mean edge success rises 0.80 → 1.00 (+0.20). However, on `heldout_compact_x`
coverage DAgger drops to 0.30 vs control 0.90, so H6 held-out transfer fails;
9 of 10 gates pass (`positive = false`). Safety holds on every variant
(0 collisions, min sep ≥6.51); coverage BC mean success 0.3056; teacher
1.00 / 0 collisions everywhere; independent PD 0.00 / collisions 1.00.
Training/eval 744.4 s; replay exact (seed 310150, 443 actions). Mixed result,
not retuned on formal seeds; frozen `drone-v0.1` remains untouched; no
benchmark freeze.

## Nineteenth task — formation convoy corridor (0224)

Four drones start in a seeded diamond/cross formation around `(24, lane_y)`
and must translate to antipodal slots around `(76, lane_y)` across a horizontal
corridor while keeping formation radius `<=11.0` (max distance to centroid) and
all drones inside corridor band `|y - lane_y| <=20.0` every tick including
reset, under canonical collision radius 1.0. The slot-tracking formation
teacher reaches 1.00 task/world success / 0 collisions / 0 formation
violations / 0 corridor violations / min separation 9.43 / peak formation
radius 8.85 / 468.8 steps / score 10.3714. Independent PD collides 1.00 and
dies (task/world 0.00, min sep 0.32, peak formation radius 17.27); generic
separation-aware avoidance reaches 0.25 world success but 0.00 task success
(collisions 0.20, violations 1.00, peak formation radius 22.49); hover and
random fail. All nine 0224 gates pass; replay exact (seed 340150, 470
actions); no learned baseline yet; frozen `drone-v0.1` untouched; no benchmark
freeze. See [`tasks/drone-formation-convoy.md`](../tasks/drone-formation-convoy.md).

0225 tests shared 17-feature local-view BC/DAgger on the 0224 task on fresh
seeds 360150–360169 (20 teacher + 2 × 20 DAgger episodes, same 64×64 MLP,
sensor range 60). Local DAgger reaches 1.00 task/world success / 0 collisions
/ 0 formation violations / 0 corridor violations / min separation 9.06 / peak
formation radius 8.96 / score 10.3714 / 467.3 steps, matching teacher (1.00 /
0 / 0 / 0 / min sep 9.31 / peak 8.89 / 468.8 steps / 10.3711). Local BC fails
(0.05 task success, 0.40 collisions, 0.95 violations, peak formation radius
50.89). A 20-feature phase-aware ablation (adds normalized tick and target
center offset) also reaches 1.00 success / 0 collisions / 0 violations, but
gives no benefit (min sep 8.59, 471.3 steps, score 10.3711); phase BC is weak
(0.00 success, 0.90 collisions). Independent PD collides 1.00; hover/random
fail. All twelve 0225 gates pass; replay exact (seed 360150, 468 actions);
phase-aware extra features are not claimed as a gain; frozen `drone-v0.1`
untouched; no benchmark freeze.

0226 tests the default-trained local DAgger policy on seven geometry variants
over fresh seeds 380150–380169: default, low_lane, high_lane, wide_travel,
far_travel, small_formation, large_formation. Local DAgger keeps 1.00
success/0 collisions/0 violations on default, high_lane, small_formation, and
large_formation; low_lane 0.90; but travel-span shifts preserve collision
safety (0 collisions, min sep ≥5.60) while breaking the formation-radius
constraint: wide_travel task 0.50 (world 1.00, formation violations 0.50, peak
formation radius 12.53) and far_travel task 0.00 (world 0.60, violations 1.00,
peak 16.16, final distance 2.01). Teacher 1.00 / 0 violations all variants;
independent PD fails all (0.00 / collisions 1.00); mean local BC 0.0143 vs
mean DAgger 0.7714. H6 constraints preserved fails; 9 of 10 gates pass
(`positive = false`); replay exact (default seed 380150, 469 actions); no
retuning; frozen `drone-v0.1` untouched; no benchmark freeze.

0227 trains coverage DAgger across four travel spans (default 24/76,
short_travel 30/70, wide_travel 18/82, far_travel 14/86; 48 teacher + 2 × 48
DAgger episodes vs default-only control 20 + 2 × 20) and evaluates on fresh
seeds 400150–400169 including three held-out travel shapes (heldout_span58
21/79, heldout_offset64 20/84, heldout_very_far 10/90). Coverage DAgger reaches
1.00 task/world success / 0 collisions / 0 violations / min separation ≥7.82 /
peak formation radius ≤9.30 on all four training variants and all three
held-out shapes; control travel mean is 0.4833 (short 1.00, wide 0.45, far
0.00) and fails held-out offset64 0.35 and very_far 0.00. Coverage BC mean is
0.00; teacher 1.00 / 0 / 0 all variants; independent PD 0.00 / collisions 1.00;
all 10 gates pass; replay exact (default seed 400150, 480 actions); no
benchmark freeze.

0228 adds RFC 0052 deterministic local observation-noise contract (Gaussian
noise seeded by `(seed, tick, 0x5EED)` on 13 continuous channels of the
17-feature local view, scaled by noise_scale in world-position units; binary
alive/visible unchanged) and compares clean 20-episode control vs
noise-augmented 48-episode BC/DAgger across noise `{0, 0.02, 0.05, 0.1, 0.2}`
on fresh seeds 420150–420169. Clean DAgger is 1.00 at 0–0.02, 0.80 at 0.05,
0.05 at 0.10, and 0.00 at 0.20; clean BC fails all levels. Noise-augmented
policies partially recover max-noise task success: noisy BC 0.90/0.85/0.80/
0.55/0.45 and noisy DAgger 0.50/0.50/0.55/0.55/0.60 across levels 0–0.2, so
H5/H6 improvement gates pass; but noisy BC has collisions 0.05–0.35 and
violations 0.10–0.55, noisy DAgger has collisions 0.15–0.30 and violations
0.40–0.50, so H7/H8 all-level robust gates fail. Teacher reference 1.00 /
0 collisions / 0 violations / min sep 9.28; independent PD 0.00 / collisions
1.00; 8/10 gates pass; replay exact (noisy DAgger noise 0.2 seed 420150, 543
actions); no retuning; frozen `drone-v0.1` untouched; no benchmark freeze.

0229 tests a fixed 4-frame per-drone noisy-observation FIFO stack (68 features,
initial frame repeated 4×, reset at tick 0) against single-frame window 1 (17
features) under the same RFC 0052 noise contract, same 48 teacher + 2 × 48
DAgger episode budget, MLP 64×64, sensor range 60, collision radius 1, on fresh
seeds 440150–440169. Single-frame BC/DAgger task success is 0.75/0.65,
0.90/0.65, 0.85/0.65, 0.75/0.65, 0.60/0.70 across noise 0–0.2; the 4-frame
stack reaches only 0.55/0.40, 0.50/0.40, 0.50/0.40, 0.50/0.40, 0.30/0.60. At
max noise stack BC is 0.30 vs single BC 0.60 and stack DAgger 0.60 vs single
DAgger 0.70 (H3/H4 fail). Stack BC has collisions 0.45–0.55 and violations
0.45–0.70; stack DAgger holds collisions 0.10 and world success 0.90 but has
formation violations 0.40–0.60 (peak formation radius 25–27 vs 11), capping
task success at 0.40–0.60 (H5/H6 fail). Teacher reference 1.00/1.00/0
collisions/0 violations/min sep 9.64; independent PD 0.00/collisions 1.00; 4 of
8 gates pass; replay exact (stack DAgger noise 0.2 seed 440150, 440 actions);
no retuning; history filtering closed negative at this budget; frozen
`drone-v0.1` untouched; no benchmark freeze.

0230 adds RFC 0053 deterministic per-drone FIFO actuation-delay queue
(initial `delay_steps` zero actions, oldest requested action applied each tick,
requested action appended, zero-delay immediate, applied actions recorded for
replay with `delay_steps` metadata, canonical state unchanged) and sweeps delays
`{0,1,2,3,5,8,10,12,15,20,25,30}` on fresh seeds 460150–460169. Teacher stays
1.00 task/world / 0 collisions / 0 violations through delay 25 (min sep 9.67 /
peak 9.04) and breaks at 30 (0.00 / violations 0.95 / peak 12.78). Clean local
DAgger stays 1.00 / 0 / 0 through delay 15 (min sep 9.31 / peak 10.17), drops
at delay 20 to 0.90 task / world 1.00 / collisions 0 / formation violations
0.10 / min sep 5.64 / peak 11.15, then fails at 25–30. Local BC fails all
delays (collisions 0.20–0.60, violations 0.95–1.00); independent PD fails all
(0.00 / collisions 1.00); hover/random fail all. H6 local DAgger robust
through delay 20 fails; 8 of 9 gates pass; replay exact (local DAgger delay 20
seed 460150, 461 actions); no retuning; frozen `drone-v0.1` untouched; no
benchmark freeze.

## Twentieth task — moving-formation convoy (0231)

Four drones start in a seeded diamond/cross formation around `(24, lane_y)`
and must swap to antipodal slots around a right-side target formation initially
at `(60, lane_y)` translating with constant velocity `(0.6, 0)` world units/s
(RFC 0048), while keeping formation radius `<=11.0` and corridor band
`|y-lane_y|<=20.0` every tick including reset under canonical collision radius
1.0. The moving-slot teacher reaches 1.00 task/world success / 0 collisions /
0 formation violations / 0 corridor violations / min separation 9.94 / peak
formation radius 9.88 / 374.9 steps / score 10.2617. Independent PD collides
1.00 and dies (min sep 0.35, peak 11.26); generic separation-aware avoidance
reaches 0.00 task/world, collisions 0.85, violations 1.00 (peak 23.13); hover
and random fail (random collisions 0.25, violations 1.00, peak 60.44; hover
score -0.235 because targets recede). All nine 0231 gates pass; replay exact
(seed 490150, 375 actions); frozen `drone-v0.1` untouched; no benchmark freeze.
A shared local-view BC/DAgger baseline (0232) reaches teacher parity with the
plain 17-feature view: 1.00 task/world success / 0 collisions / 0 formation
violations / 0 corridor violations / min separation 9.90 / peak formation
radius 10.53 / 376.4 steps / score 10.2617 (teacher 10.2616). Local BC fails
(0.00 success, 0.80 collisions, 1.00 formation/corridor violations, peak
76.24); the 20-feature phase-aware ablation also reaches 1.00 with zero
collisions/violations (min sep 10.00, peak 10.39, 373.9 steps, score 10.2615)
but gives no meaningful gain, and phase BC fails (0.00 success, 0.90
collisions). All twelve 0232 gates pass; replay exact (seed 510150, 377
actions); frozen `drone-v0.1` untouched; no benchmark freeze. A geometry and
target-velocity robustness audit (0233) is **mixed/negative**: one default
local DAgger policy preserves default (1.00 / score 10.2619), small formation
(1.00 / 0 collisions / 0 violations / peak 6.98) and slow target `(0.3,0)`
(1.00), but loses lane shifts (`low_lane` 0.15 success / 0.85 collisions;
`high_lane` 0.70 / 0.30 collisions), travel shifts (`wide_travel` 0.00 / world
0.15 / 0.85 collisions / 1.00 formation violations / peak 16.28; `far_travel`
0.00 / 1.00 collisions / 1.00 formation violations / peak 22.94), large
formation (`large_formation` 0.65 / 0.35 collisions / 0.15 formation
violations), fast target (`fast_target` 0.00 / 1.00 collisions / 0.40
formation violations), reverse target (0.00 timeout, no collisions/violations)
and vertical target (0.00 / corridor violations 1.00). Mean local BC 0.0000 vs
local DAgger 0.4091; moving teacher 1.00 on all eleven variants; independent
PD 0.00/collisions 1.00 all. H5–H8 fail (7 of 11 gates pass); no retuning;
frozen `drone-v0.1` untouched; no benchmark freeze. A geometry and
target-velocity coverage DAgger experiment (0234) is positive: coverage DAgger
trained across all 11 0233 variants reaches 1.00 task/world success / 0
collisions / 0 violations on 14 of 15 variants and 0.95 on `large_formation`
(world 1.00, 0 collisions, 0.05 formation violations, peak 11.01, min sep
11.87, score 10.2661), with min separation ≥5.80 everywhere. All four held-out
variants (`heldout_mid_lane`, `heldout_medium_target`,
`heldout_diagonal_target`, `heldout_low_lane_slow`) reach 1.00 / 0 / 0. Mean
coverage 0.9967 vs control 0.4733 vs coverage BC 0.0233; on the eight
0233-failing variants coverage 0.99375 vs control 0.21875 (+0.775). Teacher
1.00 / 0 collisions / 0 violations all 15; independent 0.00/collisions 1.00
all. All 13 gates pass; replay exact (seed 550150, 375 actions); frozen
`drone-v0.1` untouched; no benchmark freeze. A local observation-noise
robustness audit (0235, RFC 0052) is **mixed**: clean DAgger is 1.00 at noise
0–0.02 and 0.10, 0.95 at 0.05, then 0.50 at 0.20 (world 0.80, 0.20
collisions, 0.45 formation violations, peak 32.30); noise-augmented DAgger
raises max-noise success to 0.80 (H6 passes at exact threshold) but stays 0.75
at 0–0.10 with 0.15 collisions and 0.10 formation violations at every level
(H8 fails); noisy BC is 0.65/0.70/0.70/0.60/0.40 with collisions up to 0.30
and violations up to 0.60 (H5/H7 fail); clean BC fails all levels. Teacher 1.00
/ 0 collisions / 0 violations / min sep 9.94; independent 0.00 / collisions
1.00 / violations 0.40. H1–H4, H6, H9, H10 pass; H5, H7, H8 fail (7/10 gates);
no retuning; frozen `drone-v0.1` untouched; no benchmark freeze. An actuation-
delay sweep (0236, RFC 0053) is **mixed**: teacher stays 1.00 task/world
success / 0 collisions / 0 violations through delay 20, is 0.95 task / 0.05
formation violations at delay 25 (min sep 9.90 / peak 11.03), and breaks at 30
(0.00 / collisions 0.05 / violations 0.90 / peak 13.35). Clean local DAgger
is 0.95 at delays 0–3 (0.05 collisions), 1.00 at 5, 0.95 with 0.05 collisions
at 8–10, 0.85 with 0.15 collisions at 12, 0.75 task / 0.20 collisions at 15,
and 0.65 task / worlds 0.95 / 0.30 formation violations at 20 (peak 11.69),
then fails at 25–30; H6 robust-through-20 fails. Local BC is 0.05 at delay 0
and 0.00 elsewhere (collisions 0.40–0.85, violations 0.95–1.00); independent
PD fails all delays; hover/random fail all. H1–H5 and H7–H9 pass (8/9 gates);
replay exact (seed 590150 delay 20, 381 actions); frozen `drone-v0.1`
untouched; no benchmark freeze. A delay-augmented DAgger experiment (0237) is
**positive**: delayed DAgger trained across delays `{0,2,8,12,20}` reaches 1.00
task/world success / 0 collisions / 0 formation violations / 0 corridor
violations at every delay 0–20 (`0,1,2,3,5,8,10,12,15,20`), including held-out
interpolation delays `{1,3,5,10,15}` (min sep ≥9.62, peak formation radius
≤10.39). Robust mean (≤20) 1.0000 vs control 0.9050 vs delayed BC 0.4600;
high-delay mean (15,20) 1.0000 vs control 0.8000; delayed all-delay mean
0.8375 vs BC 0.3833. Clean control degrades at 15/20 and fails 25–30; delayed
BC works at low delays (0.80–0.85) but falls to 0.00 at 20; delayed DAgger
fails 25–30 (0.05/0.00 task). Teacher 1.00 / 0 / 0 through 25, breaks at 30;
independent 0.00/collisions 1.00 all. All 12 gates pass; replay exact (seed
610150 delay 20, 367 actions); frozen `drone-v0.1` untouched; no benchmark
freeze. A wind robustness and wind-augmented DAgger experiment (0238) is
**mixed**: wind-augmented DAgger trained on x-axis winds `{(0,0),(±0.2,0),
(±0.4,0)}` reaches 1.00 task/world success / 0 collisions / 0 formation and
corridor violations on all nine variants, including held-out y/diagonal winds
`(0,±0.2)`, `(±0.2,±0.2)` (min sep 8.53–9.62, peak 9.80–10.54). Control all
mean 0.7444 / nonzero 0.7250 vs wind DAgger 1.0000 / 1.0000 and wind BC 0.0222.
H3 default control fails (0.90/0.10 collisions) and H9 nonzero improvement
misses by 0.025 (`1.0000` vs `0.7250 + 0.30`), so 10 of 12 gates pass;
`positive = false`; no retuning; replay exact (seed 630150 default, 376
actions); frozen `drone-v0.1` untouched; no benchmark freeze. A velocity-aware
local observation extrapolation experiment (0239) is **negative for the
feature gain**: both 17-feature local and 19-feature velocity-aware DAgger
trained on the 11-variant coverage set average 0.6125 on four unseen velocity
extrapolations; local 0.35 vs velocity 0.60 on fast `(1.5,0)`, local 1.00 vs
velocity 0.85 on vertical-high `(0,0.4)`, local 0.10 vs velocity 0.00 on
reverse-fast `(-1.2,0)`; default and very-slow `(0.15,0)` are 1.00/0/0 for both;
teacher 1.00 / 0 collisions / 0 violations all five; BC 0.00. H7/H8 fail,
H1–H6/H9/H10 pass (8/10 gates); no retuning; frozen `drone-v0.1` untouched; no
benchmark freeze. An extrapolation-velocity coverage DAgger experiment (0240,
ADR 0124) is **positive**: adding the four 0239 extrapolation velocities to the
11-variant coverage set (15 variants, 75 teacher + 2 × 75 DAgger) reaches 1.00
task/world / 0 collisions / 0 formation+corridor violations on all nine
evaluated variants including four fresh held-out velocities `(0.2,0)`,
`(1.6,0)`, `(0,0.45)`, `(-1.4,0)` (min sep ≥6.94, peak ≤10.57; score
10.2611–10.2623), vs control extrapolation mean 0.6625 (fast 0.65/0.25
formation violations, reverse 0.00/1.00 collisions) and coverage BC 0.0333;
teacher 1.00 / 0 / 0 all; independent 0.00 / collisions 1.00 all; all 12 gates
pass; replay exact; no retuning; frozen `drone-v0.1` untouched; no benchmark
freeze. A noise-augmented extrapolation-velocity coverage DAgger experiment
(0241, ADR 0125) is **mixed**: 8/11 gates pass (H5/H7/H8 fail); noisy coverage
(15 variants × training noise `{0,0.05,0.1,0.2}`, 60 teacher + 2 × 60 DAgger)
raises high-noise mean success from 0.00 control to 0.88 (+0.88) and keeps
default/fast at 1.00 across noise 0–0.2, but vertical/reverse/slow held-out
variants retain formation violations/collisions (vertical 0.30–0.45, reverse
0.15–0.20 plus noise-0.2 collision 0.10/min sep 0.85, slow 0.05–0.15) and
zero-noise mean regresses to 0.84 vs control 0.99; noisy BC high-noise mean
0.12; teacher 1.00 / 0 / 0 all; independent 0.00 / collisions 1.00 all; replay
exact; no retuning; frozen `drone-v0.1` untouched; no benchmark freeze. See
[`tasks/drone-moving-formation.md`](../tasks/drone-moving-formation.md).

## Offline recovery-flight-log control (0243)

The offline recovery-flight-log control experiment (`world.drone.moving-formation.v1`,
ADR 0127) is **positive (10/10 gates)**: clean teacher labels are recorded on
states reached by executing teacher actions plus seeded Gaussian action noise
at cycling perturbation levels `{0,0.5,1.0,1.5}` (clipped to `[-1,1]`), with
no online student queries (`student_queries=0`). On formal seeds 730150–730169,
recovery-log BC (30 episodes, 63,736 rows) reaches **1.00 task/world success /
0 collisions / 0 formation+corridor violations / min sep 9.45 / peak 10.52 /
406.6 steps / score 10.2619**, matching teacher (1.00 / 0 / 0 / 10.09 / 9.82 /
375.0 / 10.2618). Clean 30-episode log BC is 0.00 (0.85 collisions, 1.00
violations, peak 74.78); row-matched 43-episode clean BC is 0.35 (0.65
collisions, 0.65 violations, peak 69.25). Rows clean 44,984 / matched 64,472 /
recovery 63,736; 84.3 s; replay exact (seed 730150, 381 actions, hash
`81d169bc30d428f8b186b54933f3bbabdc4dbda4df8c3130e473a84870785468`); no
retuning; frozen `drone-v0.1` untouched; no benchmark freeze. See
[`tasks/drone-moving-formation.md`](../tasks/drone-moving-formation.md).

## Offline recovery-flight-log velocity coverage (0244)

The offline recovery-flight-log velocity coverage experiment (`world.drone.moving-formation.v1`,
ADR 0128) is **mixed (8/10 gates; H5/H6 fail)**: recovery-log BC (75 episodes
cycling 15 variants × perturbation levels `{0,0.5,1.0,1.5}`, 167,012 rows, zero
online student queries) lifts 9-variant mean success from clean 0.0222 /
row-matched 0.0000 to **0.5333** (extrap 0.6000, held-out 0.3625) and default
to 0.95, but hard held-out variants remain unsafe: `heldout_fast_extrap` 0.15
with 0.85 collisions/peak 57.87, `heldout_vertical_extrap` 0.45 task / 1.00
world with 0.25 formation+0.50 corridor violations, `heldout_reverse_extrap`
0.05 with 0.20 collisions/0.50 formation; `extrap_fast` 0.25/0.75 collisions,
`extrap_reverse_fast` 0.55/0.10 collisions/0.30 formation; default 0.95/0.95
with 0.05 collisions. Teacher 1.00 / 0 / 0 all nine; independent 0.00 /
collisions 1.00 all. Rows clean 112,264 / matched 164,656 / recovery 167,012;
532.3 s; replay exact (default seed 750150, 759 actions, hash
`8c513ddb567361fdc2892f0c38d665c91f054f07377f5aed2fe5e1ab67011308`); no
retuning; frozen `drone-v0.1` untouched; no benchmark freeze. See
[`tasks/drone-moving-formation.md`](../tasks/drone-moving-formation.md).

## 2×-budget offline recovery-flight-log velocity coverage (0245)

Doubling the offline recovery-flight-log budget (`world.drone.moving-formation.v1`,
ADR 0129) is **mixed (8/10 gates; H5/H6 fail)**: recovery-log BC (150 episodes
cycling 15 variants × perturbation levels `{0,0.5,1.0,1.5}`, 334,704 rows, zero
online student queries) lifts 9-variant mean success from clean 0.0111 /
row-matched 0.0000 to **0.9000** (extrap 0.8875, held-out 0.8875); default,
very-slow, fast, vertical-high, slow-mid, and fast-heldout all reach 1.00
task/world / 0 collisions / 0 violations. Heldout vertical is 0.95 task /
1.00 world with 0.05 corridor violations; reverse variants remain 0.55
(0.05 collisions / 0.05 formation, min sep 0.96, peak 11.12) and 0.60 (0
collisions/violations, min sep 1.09, timeouts). Clean 150 BC mean 0.0111 and
matched clean 220 BC mean 0.0000. Teacher 1.00 / 0 / 0 all; independent 0.00 /
collisions 1.00 all. Rows clean 224,492 / matched 329,264 / recovery 334,704;
492.8 s; replay exact (default seed 770150, 391 actions, hash
`336bfbc79c41f4f034f982bf867386dcf2fc76235e4234b8e2a64f7fb6fa2ca0`); no
retuning; frozen `drone-v0.1` untouched; no benchmark freeze. See
[`tasks/drone-moving-formation.md`](../tasks/drone-moving-formation.md).

## Reverse-weighted offline recovery velocity coverage (0246)

Reverse-weighting the 2× offline recovery log (`world.drone.moving-formation.v1`,
ADR 0130) is **negative/mixed (8/10 gates; H5/H6 fail)**: weighting
`reverse_target` and `extrap_reverse_fast` 3× each in the 19-entry recovery
schedule (150 episodes, 327,848 rows, zero online student queries) drops
9-variant mean success to **0.6111** (extrap 0.5750, held-out 0.5500), below
0245 uniform 0.9000. Only default, very-slow, and slow-mid reach 1.00; fast and
heldout-fast 0.60 with 0.40 collisions/0.40 formation (peaks 37.76/49.89);
vertical/heldout-vertical 0.60 with 0.40 corridor violations; extrap_reverse
0.10 with 0.90 collisions/0.30 formation; heldout_reverse 0.00 with 1.00
collisions/0.40 formation. Clean/matched clean are 0.0000. Teacher 1.00 / 0 / 0
all; independent 0.00 / collisions 1.00 all. Rows clean 224,492 / matched
329,264 / recovery 327,848; 626.5 s; replay exact (default seed 790150, 382
actions, hash
`0e496f9220452ef1fdbeaa1bc0e10c0ad0e9d2b6e91ade42bff4f8d90193d09d`); no
retuning; frozen `drone-v0.1` untouched; no benchmark freeze. See
[`tasks/drone-moving-formation.md`](../tasks/drone-moving-formation.md).

## Combined geometry and sensor-range coverage for crossing-swap (0247)

One local-view DAgger policy trained across 6 crossing-swap geometries × 5
sensor ranges `{20,40,60,80,100}` (90 teacher + 2 × 90 DAgger episodes; 53,396
→ 322,132 rows) is **positive (10/10 gates)** on the 6×3 eval grid
(`{20,60,100}`, seeds 850150–850169): mean **0.9833** task success, all 18
combos ≥0.95 (12 at 1.00, six at 0.95), zero violations, min sep 8.64–9.68;
range-mismatch mean 0.9875 vs control 0.0542; mismatch (non-default/60) 0.9853
vs control 0.3206. Control default/range60 is 1.00 but all mean 0.3583;
augmented BC mean 0.2306. Teacher 1.00 / 0 violations all; independent 0.00 /
violations 1.00 all. Rows control 74,506 / augmented teacher 53,396 / DAgger
322,132; 663.6 s; replay exact (default/range60 seed 850150, 301 actions, hash
`3db40c7b1eb77dc80f1cf1cfab325ccd03c2c562bea9e7683735993c169b7b0c`); closes
world #2 item 55 for crossing-swap; no retuning; frozen `drone-v0.1` untouched;
no benchmark freeze. See
[`tasks/drone-crossing-swap.md`](../tasks/drone-crossing-swap.md).

## Action-conditioned control-dynamics prediction (0242)

The action-conditioned control-dynamics task (`world.drone.control-dynamics.v1`,
ADR 0126) is a **positive task audit (7/7 gates)**: 42 canonical-derived state
features + 40 features for a 5-tick action sequence (82 inputs) predict 42
state features 5 ticks ahead from 30 train / 12 test / 12 shift episodes of
300 ticks each (8,850/3,540/3,540 rows; 7.6 s). On formal seeds 710150–710203,
linear test MSE is 0.000164 vs copy 0.000896 (ratio 0.183), MAE 0.002606 vs
0.010464, cosine 0.999780 vs 0.998745, and action sensitivity (zeroing action
block) is 0.009892 (copy 0.0, MLP 0.016530). The task is **linear-saturated**
in-distribution; MLP is much weaker (test MSE 0.032664, cosine 0.957188). On
the unseen wind/target-velocity shift split linear improves MAE (0.008016 vs
0.013040) and cosine (0.997732 vs 0.997567) but MSE is tied/slightly worse
(0.002871 vs 0.002848) due to rare boundary/event errors; MLP shift MSE
0.190085. Replay exact (first test seed 710180, 300 actions, hash
`cb3aacf059d5f65f571ef2507dca9a49c60b18410eaf16fd84a5efb5433e0c68`); no
retuning; frozen `drone-v0.1` untouched; no benchmark freeze. See
[`tasks/drone-control-dynamics.md`](../tasks/drone-control-dynamics.md).

## Event-focused nonlinear control-dynamics prediction (0248)

The event-focused dynamics task (`world.drone.event-dynamics.v1`, ADR 0132)
is **mixed (9/11 gates; H7/H8 fail)**. On a 12×12 event-rich canonical plane
(4 drones, fast axis targets reflecting at bounds, random thrust, collision
radius 1), 47.4% of test 5-tick windows contain a discrete event (target
reflection, wall clamp, or collision death); 42 state + 40 action = 82 base
features and 130 pre-event features predict 42-state features 5 ticks ahead.
The event-aware hybrid (linear smooth base fit on non-event windows + gated
random-forest residual on event features; 50 trees, threshold 0.5) is strongly
positive in-distribution on formal seeds 830150–830224 (8,225 train / 4,189
test / 3,431 shift-wind / 4,124 shift-speed rows; 44.1 s): test MSE **0.009772**
vs copy 0.246273 and linear 0.151789 (MLP 0.317373), test event MSE 0.020339
vs copy 0.517456 / linear 0.241844, non-event 0.000237 vs copy 0.001569, cosine
0.994282. On unseen diagonal winds, hybrid all MSE is **0.038182** vs copy
0.248080 / linear 0.155465 and hybrid event MSE 0.076199 vs linear 0.242987
(overall much better, but the event ratio 0.314× misses the pre-registered
≤0.25× threshold, H7 fail). On unseen speed-4 targets, hybrid all MSE is
0.107962 (better than copy 0.129347) but worse than linear 0.091665 (H8 fail),
and gate false positives (579) inflate non-event MSE to 0.087028 vs copy
0.001243 (smooth base alone 0.000196). Replay exact (first test seed 830180,
300 actions, hash
`d567dce8f533910c0f45d116f0343a69da76b1bb5322aa24d6130e86d844a45d`); no
retuning; frozen `drone-v0.1` untouched; no benchmark freeze. See
[`tasks/drone-event-dynamics.md`](../tasks/drone-event-dynamics.md).

## First benchmark — `drone-v0.1` frozen (RFC 0051 / ADR 0098 / ADR 0101 / ADR 0102 / ADR 0103)

The first drone benchmark is **frozen as `drone-v0.1`** on 2026-12-16 after
explicit owner approval (ADR 0103; tag `drone-v0.1`). `drone-v0.1` selects
four existing task contracts spanning the cleanest current axes:

1. `world.drone.gap-waypoint.v1` — local sensing / spatial control;
2. `world.drone.random-search.v1` — partial observability / search / temporal
   memory;
3. `world.drone.noisy-partial-report.v1` — communication / bounded noise /
   history;
4. `world.drone.collision-swap.v1` — multi-agent / canonical collision.

Splits are disjoint episode-seed ranges: train `[300000, 304000)`, validation
`310000–310009`, and revised fresh test seeds `312000–312009`. Compact
feedforward MLP budgets were selected on validation; standard baselines are
trivial hover/random, task-specific scripted controllers, and BC/DAgger
(fixed-window GRU diagnostics remain optional `[train]` experiments). The
benchmark runner is `python -m fabline benchmark-drone-v01 --out results/drone-v0.1`;
artifacts live in `benchmarks/drone-v0.1/` (`benchmark.toml`, `spec.md`,
`card.md`, `freeze-review.md`, `expected/summary.json`).

The retired initial draft test block on `311000–311009` failed the old
method-specific learned gate H6 (noisy feedforward DAgger 0.70 < 0.80;
validation 1.00); no gate was lowered and no test tuning was performed. ADR
0102 replaces learned-baseline freeze gates with uniform task-validity/
scripted/trivial reference gates H1–H9, keeps learned BC/DAgger results as
reported reference evidence (including negative/mixed), and pins fresh test
seeds `312000–312009` (split digest
`1649ab71489ede98f76916ccd6aa320c462622ba5d615dba85ace0913aa0c599`). The
frozen test block passes **all nine task-validity gates** and all four exact
replay checks; learned noisy BC 0.00 / DAgger 0.80 are reference results, not
gates. Expected-summary check exits 0 with 0 mismatches. Audit evidence is in
`benchmarks/drone-v0.1/card.md` and `freeze-review.md`; the benchmark is frozen
and immutable, and changes require a new benchmark version. The scope excludes
the four-drone collision crossing (0218/0219),
delay/bouncing/cost-aware precision suites, geometry/range/wind sweeps,
blocked/local scaffolds, and multi-target/assignment/formation/3D scope.

## Second benchmark — `drone-v0.2` frozen (RFC 0054 / ADR 0133 / ADR 0134)

The second drone benchmark is **frozen** as a three-task four-drone
multi-agent/formation suite (2026-12-25; ADR 0134; tag `drone-v0.2`): `world.drone.corridor-swap.v1` (v0.1.3),
`world.drone.formation-convoy.v1` (v0.1.6), and
`world.drone.moving-formation.v1` (v0.1.0), fixed at default geometry with
canonical collision radius 1.0. Splits are train `[320000, 324000)`,
validation `326000–326009`, formal fresh test `328000–328009` (split digest
`6b6caedf2a6832822dbedc4f1feaf666f661b40bbdb17b57f880b0d367ac9118`); each task
uses 20 teacher + 2 × 20 DAgger reference episodes and 17-feature local-view
BC/DAgger MLP references (reported, not gated). On fresh test seeds
`328000–328009`, all **nine reference gates pass** and all three replays are
exact: teacher and local DAgger 1.00 task success / 0 collisions / 0
violations on all three tasks; independent PD collides 1.00; generic
separation-aware avoidance fails formation/corridor tasks (0.00 task / 1.00
violation); local BC is weak reference evidence (corridor 0.00, formation
0.20, moving 0.00); hover/random 0.00. Replays (seed 328000): corridor 434
actions hash `f6990eb921787ca295d1d79961bacfa39da47ef38c5b1bc14a650959c74e85a5`;
formation 471 actions hash
`32f3f99202604960218310a13d99416aefe3c4f0e65c42df60dbf25fa5a84bad`; moving 384
actions hash
`6d027c66eaff5569d4f6fefd41b0ba2eb946beb5a5bade13ba7e3118d621e24e`.
Robustness sweeps and prediction tasks remain outside v0.2. The benchmark is
frozen and immutable (expected-summary check 0 mismatches); changes require a
new benchmark version. Artifacts live in `benchmarks/drone-v0.2/`; runner
`python -m fabline benchmark-drone-v02 --out results/drone-v0.2`. See
[`benchmarks/drone-v0.2/card.md`](../../benchmarks/drone-v0.2/card.md).

## CLI

```bash
.venv/bin/python -m fabline drone-smoke --seed 7 --steps 100 \
  --drones 2 --obstacles 2
.venv/bin/python -m fabline drone-waypoint --out results/drone-waypoint
.venv/bin/python -m fabline drone-bc --out results/drone-bc
.venv/bin/python -m fabline drone-local --out results/drone-local
.venv/bin/python -m fabline drone-block --out results/drone-block
.venv/bin/python -m fabline drone-block-bc --out results/drone-block-bc
.venv/bin/python -m fabline drone-gap --out results/drone-gap
.venv/bin/python -m fabline drone-gap-bc --out results/drone-gap-bc
.venv/bin/python -m fabline drone-search --out results/drone-search
.venv/bin/python -m fabline drone-random-search --out results/drone-random-search
.venv/bin/python -m fabline drone-random-search-bc --out results/drone-random-search-bc
.venv/bin/python -m fabline drone-random-search-frame-bc --out results/drone-random-search-frame-bc
.venv/bin/python -m fabline drone-random-search-gru-bc --out results/drone-random-search-gru-bc
.venv/bin/python -m fabline drone-wind-search --out results/drone-wind-search
.venv/bin/python -m fabline drone-multiwind-search --out results/drone-multiwind-search
.venv/bin/python -m fabline drone-online-gru --out results/drone-online-gru
.venv/bin/python -m fabline drone-multitarget --out results/drone-multitarget
.venv/bin/python -m fabline drone-multitarget-bc --out results/drone-multitarget-bc
.venv/bin/python -m fabline drone-report --out results/drone-report
.venv/bin/python -m fabline drone-report-bc --out results/drone-report-bc
.venv/bin/python -m fabline drone-partial-report --out results/drone-partial-report
.venv/bin/python -m fabline drone-partial-report-bc --out results/drone-partial-report-bc
.venv/bin/python -m fabline drone-noisy-partial-report --out results/drone-noisy-partial-report
.venv/bin/python -m fabline drone-noisy-partial-report-bc --out results/drone-noisy-partial-report-bc
.venv/bin/python -m fabline drone-noisy-partial-report-gru-bc --out results/drone-noisy-partial-report-gru-bc
.venv/bin/python -m fabline drone-moving-report --out results/drone-moving-report
.venv/bin/python -m fabline drone-moving-report-bc --out results/drone-moving-report-bc
.venv/bin/python -m fabline drone-moving-delay-sweep --out results/drone-moving-delay-sweep
.venv/bin/python -m fabline drone-moving-delay-regime --out results/drone-moving-delay-regime
.venv/bin/python -m fabline drone-moving-delay-bc --out results/drone-moving-delay-bc
.venv/bin/python -m fabline drone-bouncing-report --out results/drone-bouncing-report
.venv/bin/python -m fabline drone-bouncing-report-bc --out results/drone-bouncing-report-bc
.venv/bin/python -m fabline drone-bouncing-speed-sweep --out results/drone-bouncing-speed-sweep
.venv/bin/python -m fabline drone-bouncing-speed-bc --out results/drone-bouncing-speed-bc
.venv/bin/python -m fabline drone-bouncing-multispeed-bc --out results/drone-bouncing-multispeed-bc
.venv/bin/python -m fabline drone-bouncing-dense-bc --out results/drone-bouncing-dense-bc
.venv/bin/python -m fabline drone-bouncing-delay-speed-grid --out results/drone-bouncing-delay-speed-grid
.venv/bin/python -m fabline drone-report-precision --out results/drone-report-precision
.venv/bin/python -m fabline drone-noisy-report-precision --out results/drone-noisy-report-precision
.venv/bin/python -m fabline drone-noisy-report-precision-sweep --out results/drone-noisy-report-precision-sweep
.venv/bin/python -m fabline drone-noisy-report-precision-threshold-sweep --out results/drone-noisy-report-precision-threshold-sweep
.venv/bin/python -m fabline drone-noisy-report-precision-validation-calibration --out results/drone-noisy-report-precision-validation-calibration
.venv/bin/python -m fabline drone-crossing-swap --out results/drone-crossing-swap
.venv/bin/python -m fabline drone-crossing-swap-bc --out results/drone-crossing-swap-bc
.venv/bin/python -m fabline drone-crossing-swap-robustness --out results/drone-crossing-swap-robustness
.venv/bin/python -m fabline drone-crossing-swap-coverage --out results/drone-crossing-swap-coverage
.venv/bin/python -m fabline drone-crossing-swap-local-bc --out results/drone-crossing-swap-local-bc
.venv/bin/python -m fabline drone-crossing-swap-local-robustness --out results/drone-crossing-swap-local-robustness
.venv/bin/python -m fabline drone-crossing-swap-sensor-sweep --out results/drone-crossing-swap-sensor-sweep
.venv/bin/python -m fabline drone-crossing-swap-range-augmented --out results/drone-crossing-swap-range-augmented
.venv/bin/python -m fabline drone-crossing-swap-geometry-range --out results/drone-crossing-swap-geometry-range
.venv/bin/python -m fabline drone-crossing-swap-threshold-sweep --out results/drone-crossing-swap-threshold-sweep
.venv/bin/python -m fabline drone-collision-swap --out results/drone-collision-swap
.venv/bin/python -m fabline drone-collision-swap-radius-sweep --out results/drone-collision-swap-radius-sweep
.venv/bin/python -m fabline drone-collision-crossing --out results/drone-collision-crossing
.venv/bin/python -m fabline drone-collision-crossing-local-bc --out results/drone-collision-crossing-local-bc
.venv/bin/python -m fabline drone-corridor-swap --out results/drone-corridor-swap
.venv/bin/python -m fabline drone-corridor-swap-local-bc --out results/drone-corridor-swap-local-bc
.venv/bin/python -m fabline drone-corridor-swap-robustness --out results/drone-corridor-swap-robustness
.venv/bin/python -m fabline drone-corridor-swap-coverage --out results/drone-corridor-swap-coverage
.venv/bin/python -m fabline drone-formation-convoy --out results/drone-formation-convoy
.venv/bin/python -m fabline drone-formation-convoy-local-bc --out results/drone-formation-convoy-local-bc
.venv/bin/python -m fabline drone-formation-convoy-robustness --out results/drone-formation-convoy-robustness
.venv/bin/python -m fabline drone-formation-convoy-coverage --out results/drone-formation-convoy-coverage
.venv/bin/python -m fabline drone-formation-convoy-noise --out results/drone-formation-convoy-noise
.venv/bin/python -m fabline drone-formation-convoy-noise-history --out results/drone-formation-convoy-noise-history
.venv/bin/python -m fabline drone-formation-convoy-delay --out results/drone-formation-convoy-delay
.venv/bin/python -m fabline drone-moving-formation --out results/drone-moving-formation
.venv/bin/python -m fabline drone-moving-formation-local-bc --out results/drone-moving-formation-local-bc
.venv/bin/python -m fabline drone-moving-formation-robustness --out results/drone-moving-formation-robustness
.venv/bin/python -m fabline drone-moving-formation-coverage --out results/drone-moving-formation-coverage
.venv/bin/python -m fabline drone-moving-formation-noise --out results/drone-moving-formation-noise
.venv/bin/python -m fabline drone-moving-formation-delay --out results/drone-moving-formation-delay
.venv/bin/python -m fabline drone-moving-formation-delay-coverage --out results/drone-moving-formation-delay-coverage
.venv/bin/python -m fabline drone-moving-formation-wind --out results/drone-moving-formation-wind
.venv/bin/python -m fabline drone-moving-formation-velocity --out results/drone-moving-formation-velocity
.venv/bin/python -m fabline drone-moving-formation-velocity-coverage --out results/drone-moving-formation-velocity-coverage
.venv/bin/python -m fabline drone-moving-formation-noise-coverage --out results/drone-moving-formation-noise-coverage
.venv/bin/python -m fabline drone-control-dynamics --out results/drone-control-dynamics
.venv/bin/python -m fabline drone-event-dynamics --out results/drone-event-dynamics
.venv/bin/python -m fabline drone-moving-formation-flight-log --out results/drone-moving-formation-flight-log
.venv/bin/python -m fabline drone-moving-formation-flight-log-coverage --out results/drone-moving-formation-flight-log-coverage
.venv/bin/python -m fabline drone-moving-formation-flight-log-coverage-scale --out results/drone-moving-formation-flight-log-coverage-scale
.venv/bin/python -m fabline drone-moving-formation-flight-log-coverage-reverse --out results/drone-moving-formation-flight-log-coverage-reverse
.venv/bin/python -m fabline drone-render --seed 7
.venv/bin/python -m fabline drone-render --seed 7 --screenshot docs/drone-view.png --ticks 40
.venv/bin/python -m fabline drone-play --out datasets/drone-human-v0.1 --seed 7
.venv/bin/python -m fabline benchmark-drone-v01 --out results/drone-v0.1
.venv/bin/python -m fabline benchmark-drone-v01 --out results/drone-v0.1 --check-expected benchmarks/drone-v0.1/expected/summary.json
.venv/bin/python -m fabline benchmark-drone-v02 --out results/drone-v0.2
.venv/bin/python -m fabline benchmark-drone-v02 --out results/drone-v0.2 --check-expected benchmarks/drone-v0.2/expected/summary.json
```

## Planned tasks

1. global waypoint/hover control — done (0165/0166);
2. local range/bearing navigation — scaffold (0167) and blocked layout (0168);
3. learned local control on the blocked layout — done, saturated (0169);
4. harder spatial layout — offset-gap wall (0170);
5. limited-data BC/DAgger — done, 0.60 → 1.00 (0171);
6. target search — partial observation, hidden target (0172);
7. randomized-target search — done; BC 0.05 → DAgger 1.00 (0173/0174);
8. frame-stack search BC — done; BC 0.50, DAgger 1.00 (0175);
9. fixed-window GRU search BC — done; BC 0.70, DAgger 1.00 (0176);
10. wind robustness — done; nominal BC 0.15, wind DAgger 1.00 (0177);
11. multi-wind generalization — done; held-out 0.925, diagonal (0178);
12. multi-direction wind training — done; BC mixed, DAgger 1.00 both (0179);
13. true online GRU — negative at matched budget (0180);
14. two-target search — task audit positive (0181);
15. centralized joint two-target BC/DAgger — done; 0.50 → 1.00 (0182);
16. scout/follower report — task audit positive; report 1.00 vs 0.00 (0183);
17. learned receiver — done; BC/DAgger 1.00, saturated (0184);
18. partial-coordinate report — task audit positive; 1.00 vs 0.00 (0185);
19. learned partial receiver — BC 0.00 → DAgger 1.00, matching teacher (0186);
20. noisy partial report — task audit positive; band 1.00 vs single 0.65 (0187);
21. learned noisy receiver — mixed; BC 0.55 → DAgger 0.70 vs teacher 1.00 (0188);
22. fixed-window GRU noisy receiver — BC 0.20 → DAgger 1.00, matching teacher (0189);
23. moving-target delayed report — lead 1.00 vs naive 0.00 (0190);
24. learned moving-target receiver — BC 1.00, saturated (0191);
25. delay sweep — flat 0–90; task tests motion prediction, not delay (0192);
26. fast delay regime — lead 1.00→0.45 across 0–90; delay matters (0193);
27. learned long-delay receiver — DAgger 0.80/0.50 vs lead 0.60/0.45; H1 mis-specified (0194);
28. bouncing-target delayed report — lead 1.00 vs stale 0.00/naive 0.00 (0195);
29. learned bouncing receiver — BC 1.00, saturated, slightly faster than teacher (0196);
30. bouncing speed sweep — velocity report needed ≥0.6; lead 1.00 throughout (0197);
31. cross-speed learned receiver — in-distribution 1.00, cross-speed mean 0.01; negative (0198);
32. multi-speed learned receiver — train speeds 1.00, held-out 0.3 fails; mixed (0199);
33. dense-speed learned receiver — DAgger 1.00 at all 17 speeds; positive (0200);
34. delay × speed grid — lead 1.00 24/25 cells; 0.85 at 1.0/60 (0201);
35. cost-aware report precision — learned reporter matches oracle; net 8.3665 vs 7.3665 (0202);
36. noisy partial-observation report precision — learned net 8.3126 vs always-state 7.4126 (0203);
37. geometry-leak audit + leak-free noise sweep — full view leaks via scout state; leak-free advantage lost at noise 10 (0204);
38. leak-free threshold sweep + calibration — no single threshold spans noise; 16-seed calibration mixed (0205);
39. validation-size + full-cutoff calibration — N=256 never regresses, gains +0.40/+0.80 high noise (0206);
40. probability-calibrated / noise-conditioned policy, history-based reporter, phase-aware observation, or turning-point sweep;
41. crossing-swap separation task — scripted separation-aware baseline positive; task-layer only (0207);
42. learned separation baseline — BC 0.10 → DAgger 0.95, 0 violations, min sep 9.90 (0208);
43. geometry-shift robustness — DAgger interior 0.90, boundary lanes 0.55/0.40, 0 violations (0209);
44. geometry-coverage DAgger recovery — 1.00/0 violations on all six variants; coverage BC 0.10–0.35 (0210);
45. factored local-observation separation policy — local BC 0.65 → DAgger 0.90/0 violations/min sep 9.77 (0211);
46. local-policy geometry robustness — 0.85–1.00/0 violations across six variants without coverage training (0212);
47. sensor-range sweep/transfer — retrained 0.95–1.00 at 20–100; range-60 transfer fails at 20 and slows at 80/100 (0213);
48. range-augmented local DAgger — one policy 1.00/0 violations at all masks 20–100 (0214);
49. separation-threshold margin sweep — sep8 teacher 1.00/local 0.85, sep10 0.85/0.65, sep12 0.20/0.00 (0215);
50. canonical collision-swap task — opt-in radius 1; independent collides 1.00/dies, sep-aware 1.00/0 collisions/min sep 9.94 (0216);
51. collision-radius safety-margin sweep — independent collides 1.00 at radii ≥0.5; teacher/local DAgger 1.00/0.90 through 8, break at 12 (0217);
52. four-drone canonical collision crossing — antipodal 4-drone crossing; independent collides 1.00/dies, all-pairs sep-aware 1.00/0 collisions/min sep 7.81 (0218);
53. learned local BC/DAgger on four-drone crossing — shared 17-feature policy; DAgger 0.75 success/0 collisions/min sep 5.96 vs teacher 0.95/9.85; BC 0.15/0.15 collisions; mixed/negative, 3 gates fail (0219);
54. do not retune 0207–0215/0219/0222/0223/0225/0226/0227/0228/0229/0230/0231/0232/0233/0234/0235/0236/0237/0238/0239/0240/0241/0242/0243/0244/0245/0246/0247/0248; future pre-registration for recurrent/GRU or explicit noise filtering, clean/noise curriculum balancing, broader wind curriculum, or held-out-aware geometry/radius curriculum under RFC 0050;
55. combined geometry+range augmentation done for crossing-swap (0247; 0.9833 mean over 6×3 grid, all combos ≥0.95/0 violations); actuator-delay task, sensor-noise contract done; corridor/formation combined variants remain open;
56. offline recovery-flight-log control done (0243; 1.00 zero-query recovery BC; clean log BC 0.00, row-matched 0.35); offline recovery-flight-log velocity coverage mixed (0244; H5/H6 fail; mean 0.5333); 2×-budget coverage mixed (0245; H5/H6 fail; mean 0.9000, six variants 1.00, reverse 0.55/0.60 and heldout vertical 0.05 corridor); reverse-weighted coverage negative/mixed (0246; mean 0.6111, reverse 0.10/0.00, fast/vertical 0.60); structured/alternative offline algorithms remain open;
57. action-conditioned control-dynamics prediction task audit done (0242; linear-saturated); event-focused nonlinear dynamics done (0248; mixed: in-distribution event hybrid positive, shift-wind event ratio and shift-speed overall fail, 9/11 gates); model-based control remains open;
58. second drone benchmark `drone-v0.2` frozen 2026-12-25 (RFC 0054/ADR 0133/0134; tag `drone-v0.2`): three four-drone fixed-geometry tasks, formal fresh block 9/9 reference gates, 3/3 exact replays, expected check 0 mismatches; pre-freeze audit complete; immutable.

## Non-goals

- full 3D/attitude/contact/manipulation;
- photoreal rendering or sim-to-real claims;
- mixing drone and factory scores;
- freezing a benchmark before a task baseline.

## Limitations

- Point-mass/holonomic; no attitude or contact.
- Circular obstacles; no occlusion model yet.
- No sensor noise in the core; report noise and delay are task-layer variants
  (0187/0190).
- The 0167 local task is not yet a sensing discriminator: sparse obstacles let
  target-only PD outperform local potential.
- The 0168 blocked task is one fixed layout; it is not a general obstacle-course
  or planning benchmark.
- BC saturates the blocked task (0169); DAgger adds no gain.
- The offset-gap task (0170) is harder for target-only control; full-data BC
  saturates, but limited-data BC is weak and DAgger recovers (0171).
- Limited-data BC is unstable; do not infer a scaling law.
- The target-search task hides the target beyond 30 units (0172); full-data BC
  still saturates. It is one fixed layout, not a general search benchmark.
- Randomized-target search (0173/0174) produces a strong BC/DAgger separation.
  A 4-frame stack lifts BC to 0.50 (0175); a 12-step GRU reaches 0.70 with 20
  teacher episodes (0176). The GRU is fixed-window; a full-episode hidden-state
  policy is still open.
- Wind robustness (0177) is one vector on one layout: nominal BC 0.15, wind BC
  0.85, wind DAgger 1.00. Multi-wind (0178) reaches 0.925 on held-out x-axis
  magnitudes. Multi-direction BC (0179) is mixed (0.60 x-axis, 0.475 diagonal),
  but DAgger reaches 1.00 on both. Not a general robustness claim.
- True online GRU is negative at the matched budget (0180: BC 0.00, DAgger
  0.45); the fixed-window GRU remains the stronger recurrent baseline. Do not
  tune this line.
- Two-target search (0181) is a multi-agent task audit; the scripted policy is
  independent per drone. The learned baseline (0182) is a centralized joint MLP,
  not communication/assignment/decentralized control. Opt-in canonical
  collision was added later (0216); no formation physics or learned collision
  baseline yet.
- Scout/follower report (0183) is one message, one direction, one target, with no
  delay/noise/bandwidth. The learned receiver (0184) is saturated at 1.00; there
  is no learned reporter yet.
- Partial-coordinate report (0185) sends only target x; the blind searches y.
  It is one scalar on one axis, not a general bandwidth protocol. The learned
  receiver (0186) fails with BC (0.00) but reaches 1.00 with DAgger, matching the
  teacher; the reporter is still scripted.
- Noisy partial report (0187) corrupts target x with `uniform(-1.8, +1.8)`.
  A single-line search drops to 0.65; a three-line band recovers 1.00. The
  receiver is scripted; delay is not tested because the target is static.
- Learned noisy receiver (0188) is mixed: BC 0.55, DAgger 0.70 vs teacher 1.00;
  H3–H5 fail. A fixed-window GRU (0189) resolves it: BC 0.20, DAgger 1.00,
  matching the teacher; history is necessary at this budget.
- Moving-target delayed report (0190) uses a constant-velocity target and a
  30-step delay. Lead 1.00 vs naive 0.00; final distance 0.96 against a 1.0
  radius, so the margin is tight. Lead and immediate tie because the motion
  model compensates the delay exactly.
- The learned moving-target receiver (0191) saturates at 1.00 BC; the report,
  elapsed time, and velocity features make the task easy. This is a baseline,
  not a challenge.
- The delay sweep (0192) is flat: lead 1.00 and naive 0.00 at delays 0–90.
  Exact motion compensation makes the delay irrelevant. The fast regime (0193)
  makes delay matter: at velocity 1.8 and 600 steps, lead falls 1.00 → 0.95 →
  0.60 → 0.45 at delays 0/30/60/90; naive stays 0.00.
- The learned long-delay receiver (0194) trained at delay 90 reaches DAgger
  0.80/0.50 at delays 60/90, beating the scripted lead (0.60/0.45). Pre-registered
  H1 was mis-specified, so the run is formally mixed; no gate was changed.
- Bouncing-target delayed report (0195) uses a no-obstacle target that bounces
  at the boundary; the report includes velocity. Lead 1.00 vs stale 0.00/naive
  0.00; reported velocity is necessary after the turn. The learned receiver
  (0196) saturates at BC 1.00 and is slightly faster than the teacher. The speed
  sweep (0197) makes stale velocity fail at 0.6+ while lead stays 1.00. A
  receiver trained at speed 0.6 fails cross-speed generalization (0.00–0.20
  elsewhere; 0198). Multi-speed training reaches 1.00 at all train speeds and
  0.7/0.9 but fails at held-out 0.3 (0199). Dense 0.1-grid training reaches
  DAgger 1.00 at all 17 eval speeds on fresh seeds (0200). The delay × speed
  grid leaves lead at 1.00 in 24/25 cells and 0.85 at speed 1.0/delay 60;
  stale is 1.00 at 0.2/0.4 and 0.00 at 0.6+; naive degrades at speed 0.2 with
  delay (1.00→0.70) (0201). Cost-aware report precision lets the scout choose
  position-only (cost 1) vs state (cost 3): learned reporter matches oracle at
  net 8.3665 vs always-state 7.3665; always-position 0.50 (0202). The noisy
  partial-observation variant removes direct velocity and adds ±1.0 position
  noise across pre/post-bounce starts: cost-aware learned net 8.3126 vs
  always-state 7.4126 vs oracle 8.4126 (0203). The 0204 audit finds the full
  25-feature view leaks target position via scout state; the leak-free
  3-feature view falls from net 8.1126 at noise ≤1.0 to 7.1115 at noise 10.0
  (below always-state 7.4126) and 6.9112 at noise 12.0. The 0205 threshold
  sweep finds no single threshold spans noise (t=0.3 matches oracle at noise 0;
  t=0.05 beats always-state at noise 10–12) and 16-seed validation calibration
  is mixed (helps high noise, loses 0.70 net at noise 1–2). The 0206 validation
  calibration shows N=256 full-cutoff never regresses vs fixed 0.20, matches
  oracle at noise 0, gains +0.40/+0.80 at noise 10/12, averages 8.0345 vs
  7.8342, and raises worst-noise net by +0.80 over N=16. The 0207 crossing-swap
  separation task is task-layer only: separation-aware PD task success 1.00 /
  violations 0 / min separation 9.94 vs independent 0.00 / 1.00 / 0.005;
  task-layer only at 0207 (opt-in canonical collision was added later in 0216;
  radius sweep 0217). The 0208 learned separation baseline shows BC
  fails (0.10 success, 0.55 violations) while two DAgger rounds recover 0.95
  success / 0.00 violations / min sep 9.90 / score 9.9476 vs teacher 1.00 /
  0.00 / 9.94 / 10.4491. The 0209 geometry-shift audit shows interior shifts
  stay at 0.90 success / 0 violations while boundary lanes degrade to
  0.55/0.40 (still 0 violations, min sep ≥9.15); teacher remains 1.00.
  Geometry-coverage DAgger (0210) trains across all six variants and reaches
  1.00 task success / 0 violations everywhere (min sep ≥8.85); coverage BC
  stays 0.10–0.35. The 0211 factored local-observation policy (11 features per
  drone, other masked outside 60) reaches local BC 0.65 success / 0.35
  violations and local DAgger 0.90 / 0 violations / min sep 9.77; its 0212
  geometry audit reaches 0.85–1.00 across all six variants with 0 violations
  and no coverage training, vs centralized control 0.55/0.40 on edge lanes.
  The 0213 sensor sweep shows retrained local DAgger 0.95–1.00 / 0 violations
  at ranges 20–100, but range-60 transfer fails at range 20 (0.00 / 1.00
  violations) and drops to 0.35 at 80/100. Range-augmented local DAgger (0214)
  trains one policy across masks 20–100 and reaches 1.00 / 0 violations at
  every mask (min sep 9.87–10.16). Threshold sweep (0215) shows separation 8
  gives teacher 1.00 / local DAgger 0.85 (min sep 9.80/9.64), 10 gives
  0.85/0.65, and 12 gives 0.20/0.00; independent fails all thresholds. The
  0216 opt-in canonical collision mechanic (`drone_collision_radius=1.0`) makes
  independent PD collide/die (task 0.00, collisions 1.00, min sep 0.18) while
  separation-aware PD succeeds 1.00 / 0 collisions / min sep 9.94; default
  radius 0.0 leaves existing behavior/hashes unchanged. The 0217 radius sweep
  finds independent collides 1.00 at radii ≥0.5, teacher/local DAgger stay
  1.00/0.90 through radius 8 (min sep 9.93/9.74), drop at 10 (0.95/0.80), and
  break at 12 (0.10/0.00 success, 0.90/0.90 collisions). The 0218 four-drone
  antipodal collision crossing makes independent PD collide and die in 1.00 of
  episodes (task/world 0.00, min sep 0.31) while an all-pairs separation-aware
  policy succeeds 1.00 / 0 collisions / min sep 7.81; hover and random fail
  (random collisions 0.05). The 0219 shared 17-feature local BC/DAgger baseline
  is mixed/negative: DAgger 0.75 success / 0 collisions / min sep 5.96 / score
  7.8423 vs teacher 0.95 / 9.8477; local BC 0.15 success / 0.15 collisions;
  H3/H4/H7 fail; do not retune at this budget.
- **Frozen benchmark:** `drone-v0.1` was **frozen on 2026-12-16** after
  explicit owner approval (ADR 0103; tag `drone-v0.1`). The frozen test block
  on fresh seeds `312000–312009` passes all nine task-validity gates, all four
  replay checks, and expected-summary check (0 mismatches). The initial draft
  H6 failure on retired test seeds `311000–311009` remains historical evidence;
  the frozen benchmark is immutable and changes require a new version.
- The 0220 corridor-swap task resolves the 0218/0219 parked-neighbor settling
  artifact with a settle-aware teacher; 0221 adds a robust settle-7 local
  BC/DAgger baseline (DAgger 1.00 success / 0 collisions / min sep 6.97; BC
  fails); 0222 geometry robustness is mixed (interior/edge_lane_low 1.00,
  edge_lane_high 0.85, zero collisions/min sep ≥4.57, H5 boundary-degradation
  gate fails); 0223 geometry-coverage DAgger is mixed (1.00 on six training
  variants + lane held-outs, edge_high 0.60 → 1.00, zero collisions/min sep
  ≥6.51, but heldout_compact_x 0.30 vs control 0.90, H6 transfer fails, 9/10
  gates pass); 0224 formation-convoy corridor task audit is positive
  (formation teacher 1.00 / 0 collisions / 0 violations / min sep 9.43 / peak
  formation radius 8.85; independent collides 1.00; generic avoidance task
  0.00 / violations 1.00; hover/random fail; 9/9 gates pass); 0225 shared
  17-feature local-view formation-convoy DAgger is positive (1.00 task/world /
  0 collisions / 0 violations / min sep 9.06 / peak formation radius 8.96 /
  score 10.3714 matches teacher; local BC fails 0.05 success/0.40 collisions;
  20-feature phase-aware ablation also 1.00 but no benefit, min sep 8.59;
  12/12 gates pass; no phase-feature gain); 0226 formation geometry robustness
  is mixed (lane/formation-radius shifts 0.90–1.00/0 collisions/0 violations;
  travel shifts keep zero collisions/min sep ≥5.60 but break formation
  constraint: wide_travel task 0.50, far_travel 0.00, peaks 12.53/16.16; H6
  fails, 9/10 gates); 0227 travel-span coverage DAgger is positive (1.00
  task/world / 0 collisions / 0 violations / min sep ≥7.82 / peak formation
  radius ≤9.30 on four travel variants and three held-out travel shapes;
  control travel mean 0.4833; coverage BC 0.00; 10/10 gates); 0228 local
  observation-noise robustness is mixed (clean DAgger 1.00 at noise 0–0.02,
  0.80 at 0.05, 0.05 at 0.1, 0.00 at 0.2; noisy BC/DAgger max-noise task
  0.45/0.60 vs clean 0.00 but H7/H8 all-level robust gates fail due
  collisions/violations, 8/10 gates); 0229 4-frame noise-history filtering is
  negative/mixed (stack BC/DAgger max-noise task 0.30/0.60 vs single 0.60/0.70;
  stack formation violations 0.40–0.70; H3–H6 fail, 4/8 gates; history
  filtering closed negative at this budget); 0230 actuation-delay contract/sweep
  is mixed (RFC 0053 deterministic queue/replay exact; teacher 1.00 through
  delay 25, breaks at 30; local DAgger 1.00 through 15, 0.90/violations 0.10 at
  20, fails 25–30; local BC fails all; H6 fails, 8/9 gates); 0231 moving-formation
  convoy task audit is positive (moving teacher 1.00 task/world / 0 collisions
  / 0 formation+corridor violations / min sep 9.94 / peak 9.88; independent
  collides 1.00; generic avoidance 0.00 task / 1.00 violations; hover/random
  fail; 9/9 gates); 0232 shared local-view moving-formation BC/DAgger is
  positive with a neutral phase-aware ablation (17-feature local DAgger 1.00
  task/world / 0 collisions / 0 violations / min sep 9.90 / score 10.2617
  matches teacher; local BC fails 0.00 success / 0.80 collisions; 20-feature
  phase-aware ablation also 1.00, min sep 10.00 / score 10.2615, no meaningful
  gain; 12/12 gates); 0233 geometry/target-velocity robustness is mixed/negative
  (default/small-formation/slow-target 1.00; lane shifts 0.15/0.85 collisions
  and 0.70/0.30 collisions; travel collisions 0.85–1.00 and formation
  violations 1.00, peaks 16.28/22.94; large formation 0.65/0.35 collisions;
  fast target 0.00/1.00 collisions; reverse timeout; vertical corridor
  violations 1.00; mean local BC 0.0000 vs local DAgger 0.4091; teacher 1.00
  all; independent 0.00/collisions 1.00 all; H5–H8 fail, 7/11 gates; no
  retune); 0234 moving-formation geometry/target-velocity coverage DAgger is
  positive (1.00 on 14/15 variants and 0.95 on large_formation with 0.05
  formation violations / 0 collisions; mean coverage 0.9967 vs control 0.4733
  vs coverage BC 0.0233; four held-out variants all 1.00; eight failing
  variants 0.99375 vs control 0.21875; teacher 1.00 all, independent
  0.00/collisions 1.00 all; 13/13 gates); 0235 moving-formation local
  observation-noise robustness is mixed (clean DAgger 1.00 at noise 0–0.02 and
  0.10, 0.95 at 0.05, 0.50 at 0.20; noisy DAgger 0.75–0.80 with 0.15
  collisions/0.10 violations all levels; noisy BC 0.40–0.70 with violations up
  to 0.60; teacher 1.00/0 collisions/0 violations; H5/H7/H8 fail, 7/10 gates;
  RFC 0052); 0236 moving-formation actuation-delay sweep is mixed (teacher
  1.00/0/0 through delay 20, 0.95/0.05 formation violations at 25, breaks at
  30; local DAgger 0.95 at delay 0–3, 1.00 at 5, 0.95 at 8–10, 0.85 at 12,
  0.75/0.20 collisions at 15, 0.65/0.30 formation violations at 20, fails
  25–30; local BC 0.00/0.05; H6 fails, 8/9 gates; RFC 0053). 0237
  delay-augmented DAgger is positive (1.00 task/world / 0 collisions / 0
  violations at every delay 0–20 including held-out {1,3,5,10,15}; robust mean
  1.00 vs control 0.905 vs delayed BC 0.46; high-delay mean 1.00 vs control
  0.80; fails 25–30; 12/12 gates); 0238 moving-formation wind robustness is
  mixed (wind DAgger 1.00 task/world / 0 collisions / 0 violations on all nine
  variants including held-out y/diagonal winds; control all 0.7444 / nonzero
  0.7250; wind BC 0.0222; H3 default control and H9 nonzero improvement fail,
  10/12 gates); 0239 velocity-aware observation extrapolation is negative
  (local and 19-feature velocity-aware both 0.6125 extrap mean; fast 0.60 vs
  0.35, vertical 0.85 vs 1.00, reverse 0.00 vs 0.10; H7/H8 fail, 8/10 gates);
  0240 extrapolation-velocity coverage DAgger is positive (1.00 task/world / 0
  collisions / 0 violations on all nine evaluated variants incl four held-out
  velocities; control extrap mean 0.6625 vs coverage 1.0000, coverage BC
  0.0333; all 12 gates); 0241 noise-augmented extrapolation-velocity coverage
  DAgger is mixed (8/11 gates; H5/H7/H8 fail; high-noise mean 0.00 → 0.88 and
  default/fast 1.00 across noise, but vertical/reverse/slow formation
  violations/collisions and zero-noise mean 0.84 vs control 0.99; noisy BC
  0.12); 0242 action-conditioned control-dynamics prediction is a positive task
  audit but linear-saturated (linear test MSE 0.000164 vs copy 0.000896,
  cosine 0.999780 vs 0.998745, action sensitivity 0.009892; MLP weaker; shift
  linear MAE/cosine beat copy but MSE tied/slightly worse; 7/7 gates); 0243
  offline recovery-flight-log control is positive (1.00 task/world / 0
  collisions / 0 violations / min sep 9.45 / score 10.2619 vs teacher 10.2618
  with zero online student queries; clean log BC 0.00, row-matched 0.35; 10/10
  gates); 0244 offline recovery-flight-log velocity coverage is mixed (8/10
  gates; H5/H6 fail; mean 0.5333 vs clean 0.0222/matched 0.0000, default 0.95,
  but hard held-out variants retain collisions/formation/corridor failures);
  0245 2×-budget coverage is mixed (8/10 gates; H5/H6 fail; mean 0.9000 vs
  clean 0.0111/matched 0.0000, six variants 1.00, reverse 0.55/0.60 and
  heldout vertical 0.05 corridor); 0246 reverse-weighted coverage is
  negative/mixed (8/10 gates; H5/H6 fail; mean 0.6111, fast/vertical 0.60,
  reverse 0.10/0.00); 0247 combined crossing-swap geometry/range coverage is
  positive (10/10 gates; mean 0.9833 across 6×3 grid, all combos ≥0.95 / 0
  violations / min sep ≥8.64; control 0.3583, BC 0.2306); 0248 event-focused
  nonlinear dynamics is mixed (9/11 gates; H7/H8 fail; test event hybrid MSE
  0.009772 vs linear 0.151789 / copy 0.246273, event 0.020339 vs 0.241844;
  shift-wind overall 0.038182 beats copy/linear but event ratio 0.314× misses
  0.25×; shift-speed 0.107962 beats copy but loses to linear 0.091665 and
  non-event 0.087028). All are outside frozen `drone-v0.1` / `drone-v0.2`.
- Minimal read-only viewer/`DroneReplay` playback and human play recording are
  implemented (ADR 0099/ADR 0100); human play currently covers single-drone
  waypoint only.
