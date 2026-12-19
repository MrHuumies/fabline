# Experiment 0229 — Fixed-window history filtering under local observation noise

- **Status:** complete (**negative/mixed**: 4 of 8 gates pass; H3–H6 fail;
  4-frame history stack does not improve single-frame noisy BC/DAgger and fails
  robust recovery; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-19
- **Type:** world #2 / local observation-noise history-stack BC/DAgger follow-up
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy_noise_history.py`
- **CLI:** `python -m fabline drone-formation-convoy-noise-history`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0052, RFC 0046, ADR 0067, ADR 0108, ADR 0112, ADR 0113,
  experiments 0203–0206, 0225, 0228

## Result in one paragraph

**A fixed 4-frame per-drone noisy-observation history stack does not improve
formation-convoy noise robustness over the single-frame policy at the matched
48-episode budget.** On fresh seeds 440150–440169 under RFC 0052 noise levels
`{0, 0.02, 0.05, 0.1, 0.2}`, single-frame BC/DAgger task success is
0.75/0.65, 0.90/0.65, 0.85/0.65, 0.75/0.65, 0.60/0.70; the 4-frame stack
reaches only 0.55/0.40, 0.50/0.40, 0.50/0.40, 0.50/0.40, 0.30/0.60. At max
noise, stack BC is 0.30 vs single BC 0.60, and stack DAgger is 0.60 vs single
DAgger 0.70, so H3/H4 fail. Stack BC has collisions 0.45–0.55 and violations
0.45–0.70; stack DAgger holds collisions 0.10 and world success 0.90 across
levels but has formation violations 0.40–0.60 (peak formation radius up to
27.22 vs limit 11), capping task success at 0.40–0.60, so H5/H6 fail. Teacher
reference is 1.00 task/world / 0 collisions / 0 violations / min sep 9.64;
independent PD 0.00 / collisions 1.00. Four of eight gates pass; `positive =
false`; no retuning; replay exact; frozen `drone-v0.1` untouched; no benchmark
freeze.

## Pilot (disclosed)

Pilot validation seeds `430150–430169`; formal seeds `440150–440169` were not
inspected before pre-registration. RFC 0052 noise contract: deterministic
Gaussian noise from `(seed, tick, 0x5EED)` on 13 continuous channels of the
17-feature local view, scaled by `noise_scale` in world-position units; binary
alive/visible unchanged. Training noise `{0, 0.05, 0.1, 0.2}`; eval noise
`{0, 0.02, 0.05, 0.1, 0.2}`.

Both conditions: 48 teacher + 2 × 48 DAgger episodes seeds 31000/32000/33000,
same 64×64 MLP max_iter 300, sensor range 60, collision radius 1. Single-frame:
window 1 (17 features). History-stack: 4-frame per-drone FIFO stack (68
features; initial frame repeated 4 times; per-tick stack update, reset at tick
0). Pilot 337.2 s; rows single 89,972 teacher / 370,708 DAgger, stack 89,972 /
472,828. Pilot task success:

| Noise | Single BC | Single DAgger | Stack BC | Stack DAgger |
|---:|---:|---:|---:|---:|
| 0.00 | 0.95 | 0.50 | 0.90 | 0.60 |
| 0.02 | 0.95 | 0.50 | 0.65 | 0.55 |
| 0.05 | 0.95 | 0.50 | 0.50 | 0.55 |
| 0.10 | 0.70 | 0.60 | 0.35 | 0.55 |
| 0.20 | 0.35 | 0.65 | 0.15 | 0.65 |

Pilot gates: H1/H2/H7/H8 pass; H3–H6 fail (negative history-filtering result).
Formal design/gates stayed unchanged; formal seeds were fresh and somewhat
harder for single-frame BC at low noise.

## Method

- Task `world.drone.formation-convoy.v1` unchanged from 0224; formation radius
  ≤11.0 and corridor band ±20 every tick including reset; canonical collision
  radius 1.0; task success = world success and no formation/corridor violation.
- RFC 0052 deterministic local observation-noise contract unchanged: 17-feature
  local view, 13 continuous channels perturbed by `(seed, tick, 0x5EED)`,
  binary alive/visible zero noise, `noise_scale` in world-position units.
- Single-frame condition: window 1; noisy BC/DAgger on 48 teacher + 2 × 48
  DAgger episodes cycling training noise `{0.0, 0.05, 0.1, 0.2}`, MLP 64×64
  max_iter 300, sensor range 60, collision radius 1.
- History condition: identical budget/seeds/architecture with per-drone 4-frame
  FIFO stack (68 features; initial frame repeated 4 times; reset at tick 0).
- Evaluate single/stack BC/DAgger on fresh seeds 440150–440169 at noise
  `{0.0, 0.02, 0.05, 0.1, 0.2}`; teacher/independent true-state references.
- Replay stack DAgger at noise 0.2 seed 440150; exact canonical state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 440150–440169)

Task success by noise level:

| Noise | Single BC | Single DAgger | Stack BC | Stack DAgger |
|---:|---:|---:|---:|---:|
| 0.00 | 0.75 | 0.65 | 0.55 | 0.40 |
| 0.02 | 0.90 | 0.65 | 0.50 | 0.40 |
| 0.05 | 0.85 | 0.65 | 0.50 | 0.40 |
| 0.10 | 0.75 | 0.65 | 0.50 | 0.40 |
| 0.20 | 0.60 | 0.70 | 0.30 | 0.60 |

- **Single BC:** collisions 0.15/0/0/0.05/0.05, violations
  0.25/0.10/0.15/0.25/0.40; world success equals task success; mean steps
  732.9/580.8/629.0/731.2/884.2; score 7.81/9.34/8.82/7.78/6.23.
- **Single DAgger:** collisions 0.25/0.20/0.20/0.15/0.25, violations
  0.30/0.30/0.35/0.35/0.25; world 0.75/0.80/0.80/0.85/0.75; score
  7.84/8.36/8.34/8.85/7.86.
- **Stack BC:** collisions 0.45/0.50/0.45/0.50/0.55, violations
  0.45/0.50/0.50/0.50/0.70; world 0.55/0.50/0.50/0.50/0.30; min sep down to
  0.0026 at 0.2; score 5.64/5.11/5.12/5.13/3.05.
- **Stack DAgger:** collisions 0.10 at every level; formation violations
  0.60/0.60/0.60/0.60/0.40 (corridor violations 0.00); world success 0.90 all
  levels; task success only 0.40/0.40/0.40/0.40/0.60 because peak formation
  radius reaches 27.22/26.18/26.10/25.22/14.21 (>11 limit); min sep
  0.89/0.83/0.46/0.15/0.95; score 9.36/9.36/9.36/9.36/9.37.
- **References:** teacher 1.00 / 1.00 / 0 collisions / 0 violations / min sep
  9.64 / peak formation radius 8.88 / 469.1 steps / score 10.3721; independent
  PD 0.00 / 0.00 / collisions 1.00 / violations 0.40 / min sep 0.34.
- Rows: single teacher 89,972 / DAgger 370,708; stack teacher 89,972 / DAgger
  472,828; training/eval 342.9 s; 20 seeds × 5 levels. Replay exact: stack
  DAgger noise 0.2 seed 440150, 440 actions, hash
  `61dd5617b2d140c45ab25b2eb0af9321a757813bf05b867c1ecd45a3b9bbeeba`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 9.64 |
| H2 independent fails | task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 stack BC over single high | stack BC max ≥ single BC max +0.20 | **fail**, 0.30 vs 0.60 |
| H4 stack DAgger over single high | stack DAgger max ≥ single DAgger max +0.20 | **fail**, 0.60 vs 0.70 |
| H5 stack BC robust | every level stack BC success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **fail**, success 0.30–0.55, collisions 0.45–0.55, violations 0.45–0.70 |
| H6 stack DAgger robust | every level stack DAgger success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **fail**, success 0.40–0.60, formation violations 0.40–0.60 despite collisions 0.10 |
| H7 replay/hash | exact | **pass** |
| H8 cost | rows/episodes/levels/seconds reported | **pass** |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **History stacking is negative for this task/budget.** At matched 48-episode
  noisy training, 4-frame stack BC is substantially worse than single-frame
  (max-noise 0.30 vs 0.60), and stack DAgger is not better at max noise (0.60
  vs 0.70) or mid/low noise (0.40 vs 0.65).
- **Stack DAgger reduces collisions and reaches world success 0.90, but breaks
  formation discipline.** Peak formation radius reaches 25–27 (>11 limit) from
  stacked noisy features, producing 0.40–0.60 formation violations; task success
  stays low despite world success. Single-frame DAgger remains the stronger
  noisy baseline.
- **Pilot negative result replicated on formal seeds.** Pilot showed no
  history improvement; formal seeds confirm H3–H6 failures.
- **Scope closed at this representation/budget.** Do not retune window, noise
  levels, budget, or formal seeds. Alternative methods (recurrent/GRU state
  estimation, explicit filtering/smoothing, or different action parameterization)
  require a new pre-registration.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report negative history-filtering result; do not retune 0229.
2. If pursuing noise robustness, pre-register a distinct method (e.g., temporal
   GRU filtering or explicit state estimation) on fresh seeds.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-formation-convoy.md`](../../tasks/drone-formation-convoy.md)
- RFC: [`../../rfcs/0052-drone-local-observation-noise.md`](../../rfcs/0052-drone-local-observation-noise.md)
- ADR: [`../../decisions/0113-drone-formation-convoy-noise-history.md`](../../decisions/0113-drone-formation-convoy-noise-history.md)
- Raw results: `results/drone-formation-convoy-noise-history/` (ignored)
