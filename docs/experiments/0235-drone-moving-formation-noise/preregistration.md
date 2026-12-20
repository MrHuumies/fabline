# Experiment 0235 — Local observation-noise robustness of moving-formation policy

- **Status:** preregistered
- **Date:** 2026-12-20
- **Type:** world #2 / moving-formation local observation-noise robustness
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_noise.py`
- **CLI:** `python -m fabline drone-moving-formation-noise`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0052, RFC 0046, RFC 0048, RFC 0050, ADR 0067, ADR 0112,
  ADR 0115–0118, experiments 0228–0229, 0231–0234

## Question

How does the shared 17-feature local-view moving-formation DAgger policy
degrade under deterministic local observation noise (RFC 0052)? Does
noise-augmented BC/DAgger training recover high-noise task success while
preserving zero-noise behavior, canonical collision safety, and
formation/corridor constraints?

## Pilot (disclosed)

Pilot eval seeds `560150–560169`; formal seeds `570150–570169` were not
inspected before this pre-registration. Observation-noise contract per RFC 0052:
additive Gaussian noise deterministically seeded by `(episode_seed, tick,
0x5EED)` on the 13 continuous channels of the 17-feature local view, scaled by
`noise_scale` in world-position units; binary `alive`/`visible` channels have
zero noise. Formal evaluation noise levels: `{0.0, 0.02, 0.05, 0.1, 0.2}`.

Task contract unchanged from 0231/0232: moving-formation default geometry and
target velocity `(0.6,0)`, formation radius ≤11, corridor band ±20 every tick
including reset, canonical collision radius 1, max 1,500 steps, rotation steps
420. Clean control = 20 teacher + 2 × 20 DAgger episodes seeds
31000/32000/33000 (rows 30,000 → 176,500); noise-augmented = 48 teacher +
2 × 48 DAgger episodes cycling training noise levels `{0.0, 0.05, 0.1, 0.2}`
(rows 71,976 → 449,700); same 17-feature local view, sensor range 60, shared
64×64 MLP max_iter 300. Pilot 511.9 s.

| Noise | Clean BC | Clean DAgger | Noisy BC | Noisy DAgger |
|---:|---:|---:|---:|---:|
| 0.00 | 0.00 | **1.00** | **0.95** | 0.85 |
| 0.02 | 0.00 | **1.00** | **0.95** | 0.85 |
| 0.05 | 0.00 | 0.95 | 0.90 | 0.85 |
| 0.10 | 0.00 | **1.00** | 0.80 | 0.75 |
| 0.20 | 0.00 | **0.80** | 0.55 | 0.75 |

(Entries are task success rates.) Pilot details: clean DAgger at noise 0.2 has
world success 1.00, 0 collisions, violations 0.20 (formation 0.20, corridor
0.00), min sep 1.12, peak formation radius 12.22, score 10.2634. Clean BC
fails all levels (0.00, collisions 0.55–0.90, violations 1.00). Noisy BC
collisions 0.05/0.05/0.10/0.15/0.25, violations 0.05/0.05/0.10/0.20/0.45,
min sep 0.58/0.88/0.25/0.78/0.29; noisy DAgger collisions
0.05/0.05/0.05/0.10/0.15, violations 0.10/0.10/0.10/0.15/0.15 (formation
0.10/0.10/0.10/0.15/0.15, corridor 0.00 all), min sep
0.98/0.97/0.95/0.98/0.96, peak formation radius 11.66–11.67. Teacher reference
1.00 task/world / 0 collisions / 0 violations / min sep 10.00 / peak 9.99;
independent PD 0.00 task/world / collisions 1.00 / violations 0.20 / min sep
0.34 / peak 11.26. Pilot replay noisy DAgger at noise 0.2 seed 560150: 471
actions, exact hash
`16f5c3b370450cd9a2f5a393b8b48050a8a80dbf4ab701038183d3599faf197e`.
Pilot gates H1, H2, H3, H9, H10 pass; H4 (clean degradation ≥0.30) fails at
0.20; H5/H6 improvement gates fail (high-noise noisy BC 0.55 and noisy DAgger
0.75 vs clean 0.80); H7/H8 all-level robust gates fail due success <0.80 and
collisions/violations. Formal design/gates are unchanged and formal seeds are
fresh.

## Method

- Task contract `world.drone.moving-formation.v1` unchanged from 0231/0232:
  moving targets translate at constant velocity (RFC 0048); task-layer
  formation radius ≤11.0 and corridor band ±20 checked every tick including
  reset; canonical collision radius 1.0; task success = world success and no
  violation.
- RFC 0052 observation-noise contract: 17-feature local view, 13 continuous
  channels perturbed by deterministic Gaussian noise from `(seed, tick, 0x5EED)`
  scaled by `noise_scale` in world-position units; binary alive/visibility
  channels zero noise; `noise_scale=0` exact zero; no canonical state change.
- Clean control: default moving task 20 teacher + 2 × 20 DAgger episodes seeds
  31000/32000/33000, trained at noise 0.
- Noise-augmented condition: 48 teacher + 2 × 48 DAgger episodes cycling
  training noise `{0.0, 0.05, 0.1, 0.2}`, same architecture/seed blocks.
- Evaluate clean BC/DAgger and noisy BC/DAgger on fresh seeds 570150–570169 at
  noise `{0.0, 0.02, 0.05, 0.1, 0.2}`; teacher and independent PD on true state
  as references.
- Replay noisy DAgger at noise 0.2 seed 570150; exact canonical state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | teacher task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails | independent task ≤0.20, collisions ≥0.80 |
| H3 clean zero-noise works | clean DAgger task success at noise 0 ≥0.80 |
| H4 clean degrades | clean DAgger success at 0 minus success at max noise ≥0.30 |
| H5 noisy BC improves high noise | noisy BC success at max noise ≥ clean DAgger max +0.30 |
| H6 noisy DAgger improves high noise | noisy DAgger success at max noise ≥ clean DAgger max +0.30 |
| H7 noisy BC robust | every noise level noisy BC success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H8 noisy DAgger robust | every noise level noisy DAgger success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H9 replay/hash | exact (noisy DAgger noise 0.2 seed 570150) |
| H10 cost | rows/episodes/levels/seconds reported |

## Freeze rule

- H1–H6 + H9–H10 pass with H7/H8 passing: full robust recovery claim valid; no
  benchmark freeze.
- H7/H8 fail: partial/insufficient recovery; report mixed/negative honestly
  and do not retune on formal seeds.
- H1/H2 fail: task/baseline invalid; stop.
- H3–H6 fail: recovery claim differs; report honestly.
- H9/H10 fail: determinism/reporting issue; fix before interpreting.
- Do not tune noise levels, noise channel scaling, episode budgets, features,
  gates, or formal seeds on test; do not retune 0231–0234.

## Do not

- Change canonical state/physics/collision or frozen `drone-v0.1`.
- Hide noise in renderer or mutate canonical state on observation.
- Freeze a benchmark or mix drone/factory scores.
