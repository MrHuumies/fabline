# Experiment 0229 — Fixed-window history filtering under local observation noise

- **Status:** preregistered
- **Date:** 2026-12-19
- **Type:** world #2 / local observation-noise history-stack BC/DAgger follow-up
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy_noise_history.py`
- **CLI:** `python -m fabline drone-formation-convoy-noise-history`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0052, RFC 0046, ADR 0067, ADR 0108, ADR 0112, ADR 0113,
  experiments 0203–0206, 0225, 0228

## Question

Does a fixed 4-frame per-drone history stack over noisy local observations
improve formation-convoy BC/DAgger robustness over the single-frame policy
under the same 48-episode noisy training budget and RFC 0052 observation-noise
contract? Specifically, does history filtering improve max-noise success or
all-level robust recovery?

## Pilot (disclosed)

Pilot validation seeds `430150–430169`; formal seeds `440150–440169` were not
inspected before pre-registration. RFC 0052 noise contract: deterministic
Gaussian noise from `(seed, tick, 0x5EED)` on 13 continuous channels of the
17-feature local view, scaled by `noise_scale` in world-position units; binary
alive/visible unchanged. Evaluation noise levels `{0.0, 0.02, 0.05, 0.1, 0.2}`;
training noise levels `{0.0, 0.05, 0.1, 0.2}`.

Both conditions use 48 teacher + 2 × 48 DAgger episodes seeds
31000/32000/33000, same 64×64 MLP max_iter 300, sensor range 60, collision
radius 1. Single-frame condition uses window 1 (17 features per drone).
History-stack condition uses a 4-frame per-drone FIFO stack (68 features per
drone; initial frame repeated 4 times; stack updates with each noisy
observation). Pilot 337.2 s; rows single 89,972 teacher / 370,708 DAgger,
stack 89,972 / 472,828.

Task success by noise level:

| Noise | Single BC | Single DAgger | Stack BC | Stack DAgger |
|---:|---:|---:|---:|---:|
| 0.00 | 0.95 | 0.50 | 0.90 | 0.60 |
| 0.02 | 0.95 | 0.50 | 0.65 | 0.55 |
| 0.05 | 0.95 | 0.50 | 0.50 | 0.55 |
| 0.10 | 0.70 | 0.60 | 0.35 | 0.55 |
| 0.20 | 0.35 | 0.65 | 0.15 | 0.65 |

Pilot details: single BC collisions 0/0/0/0.05/0.20 and violations
0.05/0.05/0.05/0.30/0.65; single DAgger collisions 0.20/0.20/0.20/0.10/0.35
and violations 0.50/0.50/0.50/0.35/0.35 (world 0.80/0.80/0.80/0.90/0.65);
stack BC collisions 0.10/0.25/0.45/0.65/0.80 and violations
0.10/0.35/0.50/0.65/0.85; stack DAgger collisions 0.05 at every level but
world 0.95 and violations 0.40/0.45/0.45/0.45/0.35 (peak formation radius
~27, so task success is capped by formation-radius violations). Teacher
reference 1.00 / 0 collisions / 0 violations / min sep 9.28 / peak 8.86;
independent PD 0.00 / collisions 1.00. Pilot replay stack DAgger noise 0.2 seed
430150: 1500 actions, exact.

Pilot gates: H1/H2/H7/H8 pass; H3 stack BC over single high, H4 stack DAgger
over single high, H5 stack BC robust, H6 stack DAgger robust fail. Formal
design/gates stay unchanged and formal seeds are fresh.

## Method

- Task `world.drone.formation-convoy.v1` unchanged from 0224; formation radius
  ≤11.0 and corridor band ±20 every tick including reset; canonical collision
  radius 1.0; task success = world success and no formation/corridor violation.
- RFC 0052 noise contract unchanged: 17-feature local view, 13 continuous
  channels perturbed deterministically by `(seed, tick, 0x5EED)`, binary
  alive/visible zero noise, `noise_scale` in world-position units.
- Single-frame condition: window 1; noisy BC/DAgger trained on 48 teacher +
  2 × 48 DAgger episodes cycling training noise `{0.0, 0.05, 0.1, 0.2}`, MLP
  64×64 max_iter 300, sensor range 60, collision radius 1.
- History condition: identical budget/seeds/architecture with per-drone
  4-frame FIFO stack (68 features; initial frame repeated 4 times; resets at
  tick 0).
- Evaluate single/stack BC/DAgger on fresh formal seeds `440150–440169` at
  noise `{0.0, 0.02, 0.05, 0.1, 0.2}`; teacher/independent true-state
  references.
- Replay stack DAgger at noise 0.2 seed 440150; exact canonical state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | teacher task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails | independent task ≤0.20, collisions ≥0.80 |
| H3 stack BC over single high noise | stack BC success at max noise ≥ single BC max +0.20 |
| H4 stack DAgger over single high noise | stack DAgger success at max noise ≥ single DAgger max +0.20 |
| H5 stack BC robust | every noise level stack BC success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H6 stack DAgger robust | every noise level stack DAgger success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H7 replay/hash | exact (stack DAgger noise 0.2 seed 440150) |
| H8 cost | rows/episodes/levels/seconds reported |

## Freeze rule

- All gates pass: 4-frame history filtering improves noisy formation robustness;
  no benchmark freeze.
- H3–H6 fail: history filtering does not recover robustness; report
  mixed/negative honestly without test tuning.
- H1/H2 fail: task/baseline invalid; stop/report.
- H7/H8 fail: determinism/reporting issue; fix before interpreting.
- Do not tune window, noise levels, episode budgets, features, gates, or formal
  seeds on test; do not retune 0228.

## Do not

- Change task/canonical state/world defaults or frozen `drone-v0.1`.
- Freeze a benchmark or mix drone/factory scores.
