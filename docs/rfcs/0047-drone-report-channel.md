# RFC 0047 — One-shot scout/follower report channel

- **Status:** accepted; experimental task-layer communication contract; no
  benchmark freeze
- **Author:** FABLINE
- **Date:** 2026-12-09
- **Related:** RFC 0046, ADR 0075,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-scout-report.md), experiment 0183

## Summary

Add a minimal communication task to world #2. Two drones share one target. The
**scout** has a target sensor; the **blind follower** does not. When the scout
first sees the target within 30 units, it sends one report containing the target
position. The blind follower uses the report to home. Without the report, the
blind follower cannot identify the target.

The channel is task-layer content. It is not a world mechanic, not canonical
state, and not a general communication model.

## Contracts

1. **World:** canonical `DroneState` with two drones, one shared target, gap
   obstacles, wind.
2. **Observation:** per-drone 28-feature local observation: own 8 features,
   16 rays, role flag, report flag, report target offset. The scout's own target
   offset is hidden beyond 30; the blind's own target offset is always zero.
3. **Action:** per-drone continuous thrust in `[-1, 1]^2`, clipped.
4. **Task:** both drones reach the shared target.
5. **Report:** at most one message per episode; payload is the target position;
   sent when the scout first sees the target; no delay, noise, or corruption.
6. **Evaluation:** seed + action replay + report metadata; canonical state hash;
   report count and cost.

## MVP scope

- 2 drones; one shared target `(82, 50)`; offset-gap wall; 16 rays each.
- Scout index 0; blind index 1.
- Blind target sensor disabled; scout report range 30.
- Scripted scout: single-drone sweep; scripted blind: sweep until report, then
  target attraction.
- No learned reporter or receiver in this RFC.

## Determinism and replay

- Report generation is deterministic from scout visibility and config.
- No global RNG; fixed timestep; ordered drones.
- The replay record stores actions and report metadata; the report itself is
  reconstructed deterministically on replay.
- The report is not in canonical state.

## Phases and kill criteria

- **Phase 1 (this RFC):** task audit, one-shot report, scripted scout/follower.
- **Phase 2:** learned reporter/receiver or cost-aware reporting.
  - The learned receiver (0184) saturates at 1.00; it is a baseline.
  - A partial-coordinate report (0185) sends only target x; the blind searches y.
  - The learned partial receiver (0186) fails with BC (0.00) but reaches 1.00
    with two DAgger rounds, matching the teacher.
- **Phase 3:** delayed/noisy channels or multi-report protocols.
  - The noisy partial report (0187) adds bounded x-noise; band search recovers
    1.00, single-line search drops to 0.65.
  - The feed-forward learned noisy receiver (0188) is mixed: BC 0.55, DAgger
    0.70 vs teacher 1.00; the line is closed at that budget.
  - A fixed-window GRU receiver (0189) reaches BC 0.20 and DAgger 1.00,
    matching the teacher; history resolves the band phase.
  - The moving-target delayed report (0190) adds constant-velocity target motion
    and a 30-step delay; lead 1.00 vs naive 0.00.
  - The delay × speed grid (0201) keeps lead at 1.00 in 24/25 cells.
  - Cost-aware report precision (0202) chooses position-only (cost 1) vs
    position+velocity (cost 3); learned reporter matches oracle and beats
    always-state net score (8.3665 vs 7.3665).
  - Noisy partial-observation report precision (0203) removes direct velocity
    and adds ±1.0 position noise across pre/post-bounce starts; cost-aware
    learned net 8.3126 vs always-state 7.4126 vs oracle 8.4126.
  - Geometry-leak audit (0204) finds the full 25-feature view reconstructs
    target position via scout state at fixed report range; leak-free 3-feature
    net falls 8.1126 at noise ≤1 to 7.1115 at noise 10 (below always-state
    7.4126).
  - Threshold sweep (0205) finds no single threshold across noise: t=0.3
    matches oracle at noise 0, t=0.05 beats always-state at noise 10–12;
    16-seed validation calibration helps high noise but loses 0.70 net at
    noise 1–2.
  - Validation-size scaling + full-cutoff calibration (0206): N=256 never
    regresses vs fixed 0.20, matches oracle at noise 0, gains +0.40/+0.80 at
    noise 10/12, and averages 8.0345 vs 7.8342.
  - Delay is now tested with motion; a static delayed exact x is still exact.

Kill or rescope if:

- the no-report baseline is not clearly worse;
- the report is redundant with the observation;
- the report cannot be replayed deterministically;
- the task becomes a general communication benchmark by accident.

## Non-goals

- Realistic radio, bandwidth, latency, or packet loss.
- Multi-hop or broadcast protocols.
- Learned communication as part of this task audit.
- A benchmark freeze.

## Do not

- Put the report in canonical state.
- Let the blind follower see the target directly.
- Claim general communication or emergent language.
- Add a learned reporter before the scripted report task is stable.
