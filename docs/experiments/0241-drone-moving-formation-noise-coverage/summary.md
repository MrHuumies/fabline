# Experiment 0241 — Noise-augmented extrapolation-velocity coverage DAgger for moving formation

- **Status:** complete (**mixed**: 8 of 11 gates pass; H5 clean transfer, H7
  all-level success, and H8 all-level safety fail; noisy-coverage DAgger raises
  high-noise mean success from 0.00 to 0.88 and keeps default/fast at 1.00
  across all noise levels, but vertical/reverse/slow held-out variants retain
  formation violations or collisions and clean transfer regresses; noisy BC is
  0.12 at high noise; no retuning; no benchmark freeze; frozen `drone-v0.1`
  untouched)
- **Date:** 2026-12-23
- **Type:** world #2 / observation-noise curriculum over extrapolation-velocity coverage
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_noise_coverage.py`
- **CLI:** `python -m fabline drone-moving-formation-noise-coverage`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0052, RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108,
  ADR 0112, ADR 0118, ADR 0119, ADR 0124, ADR 0115–0123, experiments 0225,
  0228–0229, 0231–0240

## Result in one paragraph

**Noise-augmented coverage DAgger strongly recovers high-noise success and
keeps default/fast at 1.00, but the formal result is mixed because clean
transfer and all-level safety/constraint gates fail.** On fresh seeds
690150–690169 under RFC 0052 noise levels `{0, 0.05, 0.1, 0.2}`, noisy-coverage
DAgger (15 variants × training noise `{0, 0.05, 0.1, 0.2}`, 60 teacher + 2 × 60
DAgger episodes) reaches high-noise mean **0.88** task success across default
plus four heldout velocities vs clean-coverage control **0.00** (+0.88) and
noisy BC **0.12**. Default and `heldout_fast_extrap` `(1.6,0)` are 1.00 / 0
collisions / 0 violations at every noise level. However:
`heldout_slow_mid` `(0.2,0)` is 0.85/0.90/0.95/0.95 task (world 1.00 all)
with formation violations 0.15/0.10/0.05/0.05; `heldout_vertical_extrap`
`(0,0.45)` is 0.55/0.55/0.55/0.70 task (world 1.00 all) with formation
violations 0.45/0.45/0.45/0.30 (corridor 0.00/0.00/0.00/0.05);
`heldout_reverse_extrap` `(-1.4,0)` is 0.80/0.85/0.85/0.75 task (world
1.00/1.00/1.00/0.90) with formation violations 0.20/0.15/0.15/0.15, and at
noise 0.20 collisions 0.10 / min sep 0.85. Clean control is 1.00 at noise 0 on
all five variants but collapses to 0.00 mean at noise 0.20 (0.35/0.30/0.20/
0.45/0.25 at noise 0.10). Noisy BC is 0.00–0.20 at high noise with collisions
0.65–1.00 and violations 0.75–1.00. Teacher is 1.00 / 0 / 0 all five
variants; independent PD is 0.00 / collisions 1.00 all. H1–H4, H6, H9, H10,
H11 pass; H5 noisy clean transfer, H7 all-level success, H8 all-level safety
fail; `positive = false`; no retuning; replay exact; frozen `drone-v0.1`
untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `680150–680169`; formal seeds `690150–690169` were not
inspected before pre-registration. Both conditions use the 15-variant coverage
set (11 0233 variants + four extrapolation velocities `(0.15,0)`, `(1.5,0)`,
`(0,0.4)`, `(-1.2,0)`), shared 17-feature local view, sensor range 60, shared
64×64 MLP max_iter 300, 2 DAgger rounds, seeds `31000/32000/33000`, and 60
teacher + 2 × 60 DAgger episodes:

- Control: clean noise 0, 4 episodes/variant/round.
- Noisy coverage: paired deterministic schedule over 15 variants × training
  noise `{0,0.05,0.1,0.2}`, one episode per variant×level/round.

Evaluation: default + four heldout velocities `(0.2,0)`, `(1.6,0)`,
`(0,0.45)`, `(-1.4,0)` at eval noise `{0,0.05,0.1,0.2}` (20 seeds × 5
variants × 4 levels); noisy BC at max noise. Pilot 1033.2 s.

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

Pilot summary: control zero-noise mean 1.0000 / high-noise 0.0300; noisy
coverage zero-noise 0.8800 / high-noise 0.9200 (+0.8900); noisy BC high-noise
0.1200. Rows control teacher 89,816 / final DAgger 424,412; noisy teacher
89,816 / final DAgger 551,144. Pilot replay noisy coverage at noise 0.20 seed
680150: 387 actions, hash
`81d7890f507f3f12b96cead3d6f0855c9228f4157fe2bdb7cd1e4300a3dcc893`.
Pilot H1–H4, H6, H9–H11 pass; H5/H7/H8 fail. Formal design/gates unchanged and
formal seeds fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232; 15-variant
  training set from 0240.
- RFC 0052 deterministic local observation noise on the 17-feature local view
  (seed, tick, `0x5EED`), no canonical state change.
- Control: 60 teacher + 2 × 60 DAgger episodes at noise 0, seeds
  31000/32000/33000.
- Noisy coverage: 60 teacher + 2 × 60 DAgger episodes cycling 15 variants ×
  training noise `{0,0.05,0.1,0.2}` (paired deterministic schedule, one episode
  per variant×level/round), same seeds.
- Shared 64×64 MLP (`StandardScaler`, max_iter 300, random_state 0), sensor
  range 60.
- Evaluate clean control DAgger, noisy coverage DAgger, and noisy BC at max
  noise on default + four heldout velocities × eval noise
  `{0,0.05,0.1,0.2}` over fresh seeds 690150–690169; teacher and independent
  PD references; replay noisy coverage DAgger noise 0.20 seed 690150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 690150–690169)

Rows: control teacher 89,816 / final DAgger 424,412; noisy teacher 89,816 /
final DAgger 551,144; 20 seeds × 5 variants × 4 noise levels; 942.4 s. Replay
exact: noisy coverage DAgger noise 0.20 default seed 690150, 388 actions, hash
`14b4ef1c212340a2d5fdb3f6b03345435bebab1d8e4c88d051a47cae3b7d56ed`.

| Variant | Velocity | Noise | Clean DAgger | Noisy DAgger | Noisy coll | Noisy viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | 0.00 | 1.00 | **1.00** | 0.00 | 0.00 | 9.35 | 10.83 |
| default | (0.6,0) | 0.05 | 1.00 | **1.00** | 0.00 | 0.00 | 9.34 | 10.89 |
| default | (0.6,0) | 0.10 | 0.35 | **1.00** | 0.00 | 0.00 | 9.37 | 10.85 |
| default | (0.6,0) | 0.20 | 0.00 | **1.00** | 0.00 | 0.00 | 9.43 | 10.63 |
| heldout_slow_mid | (0.2,0) | 0.00 | 1.00 | 0.85 | 0.00 | 0.15 | 9.37 | 11.29 |
| heldout_slow_mid | (0.2,0) | 0.05 | 1.00 | 0.90 | 0.00 | 0.10 | 9.36 | 11.34 |
| heldout_slow_mid | (0.2,0) | 0.10 | 0.30 | 0.95 | 0.00 | 0.05 | 9.39 | 11.30 |
| heldout_slow_mid | (0.2,0) | 0.20 | 0.00 | 0.95 | 0.00 | 0.05 | 9.45 | 11.08 |
| heldout_fast_extrap | (1.6,0) | 0.00 | 1.00 | **1.00** | 0.00 | 0.00 | 7.00 | 10.15 |
| heldout_fast_extrap | (1.6,0) | 0.05 | 0.60 | **1.00** | 0.00 | 0.00 | 7.25 | 10.16 |
| heldout_fast_extrap | (1.6,0) | 0.10 | 0.20 | **1.00** | 0.00 | 0.00 | 7.47 | 10.16 |
| heldout_fast_extrap | (1.6,0) | 0.20 | 0.00 | **1.00** | 0.00 | 0.00 | 7.78 | 10.18 |
| heldout_vertical_extrap | (0,0.45) | 0.00 | 0.95 | 0.55 | 0.00 | 0.45 | 9.35 | 12.70 |
| heldout_vertical_extrap | (0,0.45) | 0.05 | 1.00 | 0.55 | 0.00 | 0.45 | 9.34 | 12.59 |
| heldout_vertical_extrap | (0,0.45) | 0.10 | 0.45 | 0.55 | 0.00 | 0.45 | 9.37 | 12.44 |
| heldout_vertical_extrap | (0,0.45) | 0.20 | 0.00 | 0.70 | 0.00 | 0.30 | 9.44 | 12.25 |
| heldout_reverse_extrap | (-1.4,0) | 0.00 | 1.00 | 0.80 | 0.00 | 0.20 | 6.04 | 12.74 |
| heldout_reverse_extrap | (-1.4,0) | 0.05 | 0.85 | 0.85 | 0.00 | 0.15 | 5.95 | 12.78 |
| heldout_reverse_extrap | (-1.4,0) | 0.10 | 0.25 | 0.85 | 0.00 | 0.15 | 6.00 | 12.94 |
| heldout_reverse_extrap | (-1.4,0) | 0.20 | 0.00 | 0.75 | 0.10 | 0.15 | 0.85 | 13.02 |

- **Teacher:** 1.00 task/world / 0 collisions / 0 formation/corridor violations
  / min sep 10.065 / peak 10.055 on all five eval variants.
- **Independent PD:** 0.00 task/world / collisions 1.00 on all five.
- **Noisy coverage detail:** default and heldout_fast are 1.00 / world 1.00 /
  0 collisions / 0 formation+corridor violations at all four levels (min sep
  7.00–9.43, peak 10.15–10.89). heldout_slow_mid world success is 1.00 at all
  levels with formation violations 0.15/0.10/0.05/0.05 (min sep 9.36–9.45,
  peak 11.08–11.34). heldout_vertical world success is 1.00 all levels with
  formation violations 0.45/0.45/0.45/0.30 and corridor violations
  0.00/0.00/0.00/0.05 (min sep 9.34–9.44, peak 12.25–12.70). heldout_reverse
  world success is 1.00/1.00/1.00/0.90 with formation violations
  0.20/0.15/0.15/0.15 and at noise 0.20 collisions 0.10 / min sep 0.85 / peak
  13.02.
- **Clean control detail:** 1.00 at noise 0 on all five variants. At noise
  0.10 task success is 0.35 default (0.45 collisions, 0.65 formation
  violations, peak 40.64), 0.30 slow_mid (0.50 collisions, 0.70 formation
  violations), 0.20 fast (0.65 collisions, 0.65 formation violations, peak
  38.87), 0.45 vertical (0.50 collisions, 0.70 formation / 0.50 corridor
  violations, peak 26.04), 0.25 reverse (0.65 collisions, 0.70 formation
  violations). At noise 0.20 all five are 0.00 task (0.75–0.95 collisions,
  0.75–0.90 formation violations; vertical corridor 0.90).
- **Noisy BC at high noise:** mean 0.12 (default 0.20, slow 0.20, fast 0.00,
  vertical 0.00, reverse 0.20) with collisions 0.65–1.00, violations
  0.75–1.00, min sep 0.001–0.037, peak formation radius 37.62–77.15.
- **Summary:** control zero-noise mean 0.9900 / high-noise 0.0000; noisy
  coverage zero-noise mean 0.8400 / high-noise 0.8800 (+0.8800); noisy BC
  high-noise 0.1200.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 / 10.065 |
| H2 independent fails all | every eval variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 control default works | default control DAgger noise 0 task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, 1.00 / 1.00 / 0.00 / 0.00 |
| H4 control held-out clean | every heldout variant control DAgger noise 0 task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | pass, all four 1.00 / 1.00 / 0.00 / 0.00 |
| H5 noisy clean transfer | every eval variant noisy DAgger noise 0 task/world ≥0.80, collisions ≤0.05, violations ≤0.05 | fail: slow 0.85/0.15 form viol, vertical 0.55/0.45 form viol, reverse 0.80/0.20 form viol |
| H6 noisy improves high noise | mean noisy success at max noise ≥ mean control +0.30 | pass, 0.8800 vs 0.0000 (+0.8800) |
| H7 noisy all-level success | every eval variant × noise level noisy task/world ≥0.80 | fail: vertical 0.55/0.55/0.55/0.70, reverse 0.80/0.85/0.85/0.75, slow 0.85/0.90 at low noise |
| H8 noisy all-level safety | every eval variant × noise level collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | fail: vertical formation 0.30–0.45, reverse formation 0.15–0.20 and noise-0.2 collision 0.10/min sep 0.85, slow formation 0.05–0.15 |
| H9 noisy BC weak at high noise | mean noisy BC max-noise success ≤0.20 | pass, 0.1200 |
| H10 replay/hash | exact (noisy coverage DAgger noise 0.20 default seed 690150) | pass |
| H11 cost | rows/seeds/variants/levels/seconds reported | pass |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **High-noise recovery is large and consistent.** Noisy coverage lifts
  high-noise mean task success from 0.00 (control) to 0.88 and improves every
  variant; default and heldout_fast stay 1.00 with zero collisions/violations
  at every noise level, while clean control collapses to 0.00 at noise 0.20.
- **Coverage + noise still fails safety/constraints on harder heldout
  velocities.** Vertical heldout has zero collisions but 0.30–0.45 formation
  violations (world success 1.00, task penalized); reverse heldout keeps
  0.15–0.20 formation violations and at noise 0.20 collides 0.10 with min sep
  0.85; slow_mid has 0.05–0.15 formation violations. H8 fails; H7 fails because
  task success is below 0.80 on those variants even when world success is 1.00.
- **Clean transfer regresses.** Adding noise augmentation to the same 60
  episodes lowers clean zero-noise mean from 0.99 to 0.84; vertical heldout
  clean task is 0.55 (0.45 formation violations) and reverse 0.80 (0.20
  formation violations). H5 fails.
- **Noisy BC is not viable.** At high noise it averages 0.12 with collisions
  0.65–1.00, violations 0.75–1.00, and peak formation radius up to 77.15; H9
  confirms DAgger is doing the work.
- **Pilot vs formal.** Pilot noisy coverage zero/high means 0.88/0.92 vs
  formal 0.84/0.88; control high mean 0.03 vs 0.00; both fail H5/H7/H8 with
  the same vertical/reverse/slow safety pattern. Report mixed without
  retuning.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report mixed noise-coverage result (H5/H7/H8 fail); do not retune 0241 or
   0228–0240.
2. If pursuing noise robustness, a new pre-registration (e.g., clean/noise
   curriculum balancing, history/recurrent filtering, or safer policy shaping)
   is required on fresh seeds.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- RFC: [`../../rfcs/0052-drone-local-observation-noise.md`](../../rfcs/0052-drone-local-observation-noise.md),
  [`../../rfcs/0048-drone-moving-targets.md`](../../rfcs/0048-drone-moving-targets.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- ADR: [`../../decisions/0125-drone-moving-formation-noise-coverage.md`](../../decisions/0125-drone-moving-formation-noise-coverage.md)
- Raw results: `results/drone-moving-formation-noise-coverage/` (ignored)
