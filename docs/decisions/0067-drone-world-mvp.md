# ADR 0067 — Accept the 2D drone world MVP

- **Status:** accepted; MVP core and first task diagnostics implemented; no
  benchmark freeze
- **Date:** 2026-12-04
- **Related:** RFC 0046, [world card](../worlds/drone.md),
  [coverage map](../coverage-map.md), ADR 0066
- **Predecessor:** `factory-v0.19` remains the current benchmark; the factory
  method line is closed as diagnostic

## Context

The factory line cannot generate continuous physics, egocentric sensor streams,
actuator/sensor failure, or natural multi-agent formation data. Those are data
gaps, not more factory content. A minimal 2D drone world can generate them while
reusing FABLINE's contracts.

## Decision

Accept `drone` as an isolated world #2 MVP:

- 2D point-mass drones, continuous thrust, drag, wind, battery, circular
  obstacles, waypoint targets;
- deterministic fixed-step core, no global RNG, canonical state hash;
- `DroneReplay` seed + action log + metadata;
- pure `render_state()` for later visual replay/human recording;
- no benchmark freeze and no change to the factory ladder.

The core and determinism/replay tests are implemented. Follow-up experiments
add the global waypoint task (0165), BC/DAgger (0166), the first local
range/obstacle scaffold (0167), the blocked-waypoint task (0168, ADR 0068), its
BC/DAgger baseline (0169), the offset-gap task (0170, ADR 0069), and its
limited-data BC/DAgger baseline (0171), the target-search task (0172, ADR 0070),
randomized-target search/BC (0173/0174, ADR 0071), frame-stack search BC
(0175), GRU search BC (0176), wind robustness (0177, ADR 0072), and multi-wind
generalization (0178, ADR 0073), multi-direction wind training (0179), and the
true online GRU negative (0180), two-target search (0181, ADR 0074), and
centralized joint two-target BC/DAgger (0182), and the scout/follower report
task (0183, ADR 0075), the report receiver baseline (0184), and the
partial-coordinate report (0185, ADR 0076), its learned receiver (0186), the
noisy partial-coordinate report (0187, ADR 0077), the negative feed-forward
noisy receiver (0188), the positive fixed-window GRU noisy receiver (0189), and
the moving-target delayed report (0190, RFC 0048/ADR 0078), its saturated learned
receiver (0191), the flat delay sweep (0192), the fast delay-sensitive regime
(0193), the mixed learned long-delay receiver (0194), the bouncing-target
delayed report (0195, ADR 0079), its saturated learned receiver (0196), the
bouncing speed sweep (0197), the negative cross-speed learned receiver (0198),
the mixed multi-speed learned receiver (0199), the positive dense-speed
learned receiver (0200), the bouncing delay × speed grid (0201), the
cost-aware report-precision task + learned reporter (0202, ADR 0080), the
noisy partial-observation report-precision task + learned cost-aware reporter
(0203, ADR 0081), the geometry-leak audit + leak-free noise sweep (0204, ADR
0082), the leak-free threshold sweep + validation-calibration audit (0205, ADR
0083), the validation-size + full-cutoff calibration audit (0206, ADR 0084),
the task-layer crossing-swap separation task (0207, ADR 0085), its learned
BC/DAgger separation baseline (0208, ADR 0086), its geometry-shift
robustness audit (0209, ADR 0087), the geometry-coverage DAgger recovery
(0210, ADR 0088), the factored local-observation separation policy (0211, ADR
0089), its geometry-shift robustness audit (0212, ADR 0090), the local
sensor-range sweep/transfer audit (0213, ADR 0091), and the range-augmented
local DAgger training (0214, ADR 0092), and the separation-threshold
safety-margin sweep (0215, ADR 0093), and the opt-in canonical collision
mechanic + collision-swap task audit (0216, RFC 0050, ADR 0094), and the
collision-radius safety-margin sweep (0217, ADR 0095), and the four-drone
canonical collision crossing task audit (0218, ADR 0096), and the mixed
shared local-view BC/DAgger baseline (0219, ADR 0097). RFC 0051 / ADR 0098
scope the first drone benchmark `drone-v0.1`, packaged in ADR 0101, revised
with task-validity gates/fresh test seeds in ADR 0102, and frozen in ADR 0103
after explicit owner approval. The later four-drone corridor-swap task audit
(0220, ADR 0104), shared local-view BC/DAgger baseline (0221, ADR 0105),
geometry-shift robustness audit (0222, ADR 0106), geometry-coverage DAgger
audit (0223, ADR 0107), formation-convoy corridor task audit (0224, ADR 0108),
shared local-view formation-convoy BC/DAgger baseline (0225, ADR 0109),
formation-convoy geometry robustness audit (0226, ADR 0110), travel-span
coverage DAgger audit (0227, ADR 0111), and local observation-noise contract
and robustness audit (0228, ADR 0112), fixed-window history-filtering audit
(0229, ADR 0113), actuation-delay contract/sweep (0230, ADR 0114),
moving-formation convoy task audit (0231, ADR 0115), shared local-view
moving-formation BC/DAgger baseline (0232, ADR 0116), its mixed/negative
geometry/target-velocity robustness audit (0233, ADR 0117), and its positive
geometry/target-velocity coverage DAgger (0234, ADR 0118), and its mixed local
observation-noise robustness audit (0235, ADR 0119), and its mixed
moving-formation actuation-delay sweep (0236, ADR 0120), and its positive
delay-augmented DAgger (0237, ADR 0121), and its mixed moving-formation wind
robustness/wind-augmented DAgger (0238, ADR 0122), its negative
velocity-aware observation extrapolation (0239, ADR 0123), its positive
extrapolation-velocity coverage DAgger (0240, ADR 0124), and its mixed
noise-augmented extrapolation-velocity coverage DAgger (0241, ADR 0125), and
its action-conditioned control-dynamics prediction task audit (0242, ADR 0126),
its positive offline recovery-flight-log control (0243, ADR 0127), and its
mixed offline recovery-flight-log velocity coverage (0244, ADR 0128), and its
mixed 2×-budget offline recovery-flight-log velocity coverage (0245, ADR 0129),
its negative/mixed reverse-weighted recovery coverage (0246, ADR 0130),
its positive combined geometry/range crossing-swap coverage (0247, ADR 0131),
and its mixed event-focused nonlinear dynamics audit (0248, ADR 0132) do not
change the frozen benchmark; the separate frozen `drone-v0.2` benchmark
(RFC 0054/ADR 0133/0134) also leaves `drone-v0.1` immutable. A minimal read-only viewer/replay player and
human play recorder are added later in ADR 0099/ADR 0100; they are not part of
this ADR.

## Consequences

- The factory ladder stays at `factory-v0.19`; `factory-v0.6` unchanged.
- The drone world is experimental until a task and baselines pass their gates.
- Human play data can be recorded with the same replay format; the renderer is a
  client, not the state owner.
- A frozen drone benchmark, renderer, or 3D/contact expansion requires a
  separate decision; `drone-v0.1` is scope-only and not frozen.

## Alternatives

- **Extend the factory world with physics.** Rejected: discrete/task-layer core
  and frozen benchmarks; high coupling.
- **Full 3D/contact robotics MVP.** Rejected: scope and determinism cost.
- **Data-only offline logs.** Rejected: no continuous/physics generator.
- **Freeze a drone benchmark now.** Rejected at the time: no task baseline or
  renderer. The later waypoint task is saturated and the local task is not yet a
  sensing discriminator, so the no-freeze decision still holds.
