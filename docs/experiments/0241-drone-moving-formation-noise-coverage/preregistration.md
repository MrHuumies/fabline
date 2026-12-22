# Experiment 0241 — Noise-augmented extrapolation-velocity coverage DAgger for moving formation

- **Status:** preregistered
- **Date:** 2026-12-23
- **Type:** world #2 / observation-noise curriculum over extrapolation-velocity coverage
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_noise_coverage.py`
- **CLI:** `python -m fabline drone-moving-formation-noise-coverage`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0052, RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108,
  ADR 0112, ADR 0118, ADR 0119, ADR 0124, ADR 0115–0123, experiments 0225,
  0228–0229, 0231–0240

## Question

Does a matched-budget noise-augmented DAgger curriculum over the 15-variant
extrapolation-velocity coverage set achieve safe all-level local
observation-noise robustness and held-out velocity transfer, compared with a
clean noise-zero control trained on the same variants and budget?

## Pilot (disclosed)

Pilot validation seeds `680150–680169`; formal seeds `690150–690169` were not
inspected before this pre-registration. Both conditions use the 15-variant
coverage set (11 0233 variants + four 0239/0240 extrapolation velocities
`(0.15,0)`, `(1.5,0)`, `(0,0.4)`, `(-1.2,0)`), shared 17-feature local view,
sensor range 60, shared 64×64 MLP max_iter 300, 2 DAgger rounds, training
seeds `31000/32000/33000`, and 60 teacher + 2 × 60 DAgger episodes:

- **Control:** clean training at noise 0 (15 variants, 4 episodes/variant/round).
- **Noisy coverage:** cyclic noise schedule over the 15 variants and training
  noise levels `{0.0, 0.05, 0.1, 0.2}` (one episode per variant×level/round;
  paired deterministic schedule, same per-variant episode count).

Evaluation uses default plus the four 0240 held-out velocities
`(0.2,0)`, `(1.6,0)`, `(0,0.45)`, `(-1.4,0)` at eval noise levels
`{0.0, 0.05, 0.1, 0.2}` (20 seeds × 5 variants × 4 levels); noisy BC is
evaluated at max noise 0.20. Pilot 1033.2 s.

| Variant | Velocity | Split | Noise | Clean DAgger | Noisy DAgger | Noisy coll | Noisy form viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | base | 0.00 | 1.00 | **1.00** | 0.00 | 0.00 | 9.19 | 10.70 |
| default | (0.6,0) | base | 0.05 | 1.00 | **1.00** | 0.00 | 0.00 | 8.99 | 10.62 |
| default | (0.6,0) | base | 0.10 | 0.50 | **1.00** | 0.00 | 0.00 | 8.89 | 10.49 |
| default | (0.6,0) | base | 0.20 | 0.00 | **1.00** | 0.00 | 0.00 | 8.74 | 10.28 |
| heldout_slow_mid | (0.2,0) | heldout | 0.00 | 1.00 | 0.95 | 0.00 | 0.05 | 9.27 | 11.02 |
| heldout_slow_mid | (0.2,0) | heldout | 0.05 | 1.00 | 1.00 | 0.00 | 0.00 | 9.09 | 10.94 |
| heldout_slow_mid | (0.2,0) | heldout | 0.10 | 0.30 | 1.00 | 0.00 | 0.00 | 8.98 | 10.83 |
| heldout_slow_mid | (0.2,0) | heldout | 0.20 | 0.00 | 1.00 | 0.00 | 0.00 | 8.83 | 10.59 |
| heldout_fast_extrap | (1.6,0) | heldout | 0.00 | 1.00 | 1.00 | 0.00 | 0.00 | 7.70 | 10.13 |
| heldout_fast_extrap | (1.6,0) | heldout | 0.05 | 0.70 | 1.00 | 0.00 | 0.00 | 7.70 | 10.05 |
| heldout_fast_extrap | (1.6,0) | heldout | 0.10 | 0.40 | 1.00 | 0.00 | 0.00 | 7.81 | 9.96 |
| heldout_fast_extrap | (1.6,0) | heldout | 0.20 | 0.05 | 1.00 | 0.00 | 0.00 | 7.61 | 9.97 |
| heldout_vertical_extrap | (0,0.45) | heldout | 0.00 | 1.00 | 0.60 | 0.00 | 0.40 | 9.19 | 12.53 |
| heldout_vertical_extrap | (0,0.45) | heldout | 0.05 | 1.00 | 0.60 | 0.00 | 0.40 | 9.08 | 12.41 |
| heldout_vertical_extrap | (0,0.45) | heldout | 0.10 | 0.55 | 0.65 | 0.00 | 0.35 | 9.01 | 12.25 |
| heldout_vertical_extrap | (0,0.45) | heldout | 0.20 | 0.10 | 0.70 | 0.00 | 0.30 | 8.92 | 11.93 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 0.00 | 1.00 | 0.85 | 0.05 | 0.10 | 0.96 | 12.74 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 0.05 | 1.00 | 0.85 | 0.05 | 0.10 | 0.92 | 12.83 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 0.10 | 0.15 | 0.85 | 0.05 | 0.10 | 0.96 | 12.50 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 0.20 | 0.00 | 0.90 | 0.05 | 0.05 | 0.99 | 11.73 |

Pilot summary: control zero-noise mean 1.0000, high-noise mean 0.0300; noisy
coverage zero-noise mean 0.8800, high-noise mean 0.9200 (+0.8900 over
control); noisy BC high-noise mean 0.1200. Rows control teacher 89,816 /
final DAgger 424,412; noisy teacher 89,816 / final DAgger 551,144. Pilot
replay noisy coverage at noise 0.20 seed 680150: 387 actions, exact hash
`81d7890f507f3f12b96cead3d6f0855c9228f4157fe2bdb7cd1e4300a3dcc893`.
Pilot H1–H4, H6, H9–H11 pass; H5 clean transfer, H7 all-level success, and H8
all-level safety fail. Formal design/gates are unchanged and formal seeds are
fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232 (formation
  radius ≤11.0, corridor band ±20, canonical collision radius 1.0, default
  target velocity `(0.6,0)`); 15-variant training set from 0240.
- RFC 0052 deterministic local observation noise on the 17-feature local view
  (seed, tick, `0x5EED`), no canonical state change.
- Control: 60 teacher + 2 × 60 DAgger episodes, noise 0, seeds
  31000/32000/33000.
- Noisy coverage: 60 teacher + 2 × 60 DAgger episodes cycling 15 variants ×
  training noise `{0, 0.05, 0.1, 0.2}` (paired deterministic schedule, one
  episode per variant×level/round), same seeds.
- Evaluate clean control DAgger, noisy coverage DAgger, and noisy coverage BC
  (at max noise) on default + four heldout velocities × eval noise
  `{0, 0.05, 0.1, 0.2}` over fresh seeds 690150–690169; teacher and
  independent PD references; replay noisy coverage DAgger at noise 0.20 seed
  690150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails all | every eval variant task ≤0.20, collisions ≥0.80 |
| H3 control default works | default control DAgger at noise 0 task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H4 control held-out clean | every heldout variant control DAgger at noise 0 task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H5 noisy clean transfer | every eval variant noisy coverage DAgger at noise 0 task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H6 noisy improves high noise | mean noisy DAgger success at max noise across five eval variants ≥ mean control DAgger at max noise +0.30 |
| H7 noisy all-level success | every eval variant × eval noise level noisy coverage DAgger task/world ≥0.80 |
| H8 noisy all-level safety | every eval variant × eval noise level noisy coverage DAgger collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 × collision radius |
| H9 noisy BC weak at high noise | mean noisy BC success at max noise across five eval variants ≤0.20 |
| H10 replay/hash | exact (noisy coverage DAgger noise 0.20 default seed 690150) |
| H11 cost | rows/seeds/variants/levels/seconds reported |

## Freeze rule

- All gates pass: noise-augmented extrapolation-velocity coverage achieves safe
  all-level noise robustness and held-out velocity transfer at matched budget;
  report positive; no benchmark freeze.
- Any gate fails: report mixed/negative honestly without test tuning; do not
  lower gates or retune budgets/levels/variants on formal seeds.
- H1/H2/H3/H4 fail: task/baseline invalid; report.
- H10/H11 fail: determinism/reporting issue; fix before interpreting.
- Do not tune observations, features, training budgets, variants, noise levels,
  gates, or formal seeds on test; do not retune 0228–0240.

## Do not

- Change canonical state/physics/collision/noise or frozen `drone-v0.1`.
- Add hidden state, new features, or new mechanics.
- Freeze a benchmark or mix drone/factory scores.
