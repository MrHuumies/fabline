# ADR 0113 — Test fixed-window history filtering under local observation noise

- **Status:** accepted; **negative/mixed** result (0229; 4 of 8 gates pass;
  H3–H6 fail; 4-frame history stack does not improve noisy formation-convoy
  BC/DAgger and fails robust recovery; no gates lowered; no retuning; frozen
  `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-19
- **Related:** RFC 0052, RFC 0046, ADR 0067, ADR 0108, ADR 0112,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-formation-convoy.md), experiments 0203–0206,
  0225, 0228–0229

## Context

0228 introduced the RFC 0052 deterministic local observation-noise contract on
the formation-convoy local view and was mixed: clean-trained DAgger worked at
noise 0–0.02 and collapsed by 0.1–0.2; 48-episode noise-augmented BC/DAgger
partially recovered high-noise success (0.45/0.60 at noise 0.2 vs clean 0.00)
but had collisions/violations and failed all-level robust gates H7/H8. A
natural method follow-up is temporal history filtering: stack recent noisy
local observations per drone so a policy can average/filter noise.

## Decision

Add experiment/code 0229:

- Task/contract `world.drone.formation-convoy.v1` and RFC 0052 noise contract
  unchanged from 0224/0228; eval noise `{0, 0.02, 0.05, 0.1, 0.2}`, train noise
  `{0, 0.05, 0.1, 0.2}`.
- Single-frame condition: window 1 (17 features), 48 teacher + 2 × 48 DAgger
  episodes seeds 31000/32000/33000, shared 64×64 MLP max_iter 300, sensor range
  60, collision radius 1.
- History condition: identical budget/seeds/architecture with per-drone 4-frame
  FIFO stack (68 features; initial frame repeated 4 times; reset at tick 0).
- Evaluate single/stack BC/DAgger on fresh formal seeds 440150–440169; teacher/
  independent true-state references; replay stack DAgger noise 0.2 seed 440150.
- Pre-registered H1–H8; no task/world defaults/canonical collision changes;
  frozen `drone-v0.1` untouched; no benchmark freeze.

## Consequences

- Formal 0229: single BC task success 0.75/0.90/0.85/0.75/0.60 and single DAgger
  0.65/0.65/0.65/0.65/0.70 across noise 0–0.2; stack BC
  0.55/0.50/0.50/0.50/0.30 and stack DAgger 0.40/0.40/0.40/0.40/0.60.
- At max noise stack BC 0.30 vs single BC 0.60 and stack DAgger 0.60 vs single
  DAgger 0.70: **H3/H4 fail**. Stack BC collisions 0.45–0.55 and violations
  0.45–0.70; stack DAgger collisions 0.10 and world success 0.90 but formation
  violations 0.40–0.60 (peak formation radius 25–27 vs limit 11) cap task
  success at 0.40–0.60: **H5/H6 fail**. H1/H2/H7/H8 pass; `positive = false`.
- Teacher reference 1.00 / 0 collisions / 0 violations / min sep 9.64 / peak
  formation radius 8.88; independent PD 0.00 / collisions 1.00.
- Replay exact: stack DAgger noise 0.2 seed 440150, 440 actions, hash
  `61dd5617b2d140c45ab25b2eb0af9321a757813bf05b867c1ecd45a3b9bbeeba`.
- Training/eval 342.9 s; rows single 89,972/370,708, stack 89,972/472,828;
  20 seeds × 5 levels. Pilot 430150–430169 also failed H3–H6; formal confirmed.
- Fixed 4-frame history filtering is closed as negative at this representation/
  budget; alternative recurrent/GRU or explicit filtering methods need a new
  pre-registration. Frozen `drone-v0.1` unchanged; no benchmark freeze.

## Alternatives

- **Increase window/budget or tune noise levels to rescue history.** Rejected:
  would tune method/hyperparameters on closed validation/formal; report negative.
- **Keep 0228 single-frame noisy baseline as primary.** Yes: single-frame remains
  stronger than 4-frame stack; 0228 mixed result unchanged.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
