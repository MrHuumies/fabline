# Experiment 0228 — Local observation-noise robustness of formation-convoy policy

- **Status:** preregistered
- **Date:** 2026-12-18
- **Type:** world #2 / local observation-noise contract + noise-augmented BC/DAgger
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy_noise.py`
- **CLI:** `python -m fabline drone-formation-convoy-noise`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0052, RFC 0046, RFC 0050, ADR 0067, ADR 0108, ADR 0112,
  experiments 0203–0206, 0224–0225

## Question

How does the shared 17-feature local-view formation-convoy DAgger policy
degrade under deterministic local observation noise? Does noise-augmented
BC/DAgger training recover high-noise task success while preserving zero-noise
behavior, canonical collision safety, and formation/corridor constraints?

## Pilot (disclosed)

Pilot eval seeds `410150–410169`; formal seeds `420150–420169` were not
inspected before this pre-registration. Observation-noise contract per RFC 0052:
additive Gaussian noise deterministically seeded by `(episode_seed, tick,
0x5EED)` on the 13 continuous channels of the 17-feature local view, scaled by
`noise_scale` in world-position units; binary `alive`/`visible` channels have
zero noise. Formal evaluation noise levels: `{0.0, 0.02, 0.05, 0.1, 0.2}`.
Pilot pilot sweep found scale 0.25+ already destroys the clean policy, so the
useful regime is 0–0.2.

Training: clean control = default geometry 20 teacher + 2 × 20 DAgger episodes
seeds 31000/32000/33000 (rows 37,492 → 193,788); noise-augmented = 48 teacher
+ 2 × 48 DAgger episodes cycling training noise levels `{0.0, 0.05, 0.1, 0.2}`
with both clean and noisy BC/DAgger evaluated, same 17-feature view, sensor
range 60, shared 64×64 MLP max_iter 300, canonical collision radius 1.
Pilot 513.5 s; noisy rows 89,972 → 370,708.

| Noise | Clean BC | Clean DAgger | Noisy BC | Noisy DAgger |
|---:|---:|---:|---:|---:|
| 0.00 | 0.05 | **1.00** | **0.95** | 0.75 |
| 0.02 | 0.05 | **1.00** | **0.95** | 0.70 |
| 0.05 | 0.00 | **0.80** | **0.95** | 0.70 |
| 0.10 | 0.00 | 0.00 | **0.90** | 0.70 |
| 0.20 | 0.00 | 0.00 | **0.70** | **0.75** |

(Entries are task success rates.) Pilot details: clean DAgger at 0.05 has
0 collisions / 0.20 violations / peak formation radius 11.45 (score 10.3725);
clean DAgger at 0.1–0.2 has 0.25–0.90 collisions and 1.00 violations. Noisy BC
has collisions 0.05/0/0/0/0, violations 0.05/0.05/0.05/0.10/0.30, min sep
0.94/1.26/1.62/2.09/1.37, peak formation radius 44.0/39.1/39.3/42.3/49.5
across levels; noisy DAgger has collisions 0.10/0.10/0.15/0.15/0.15, world
success 0.90/0.90/0.85/0.85/0.85, violations 0.25/0.30/0.30/0.30/0.25, min sep
0.20/0.01/0.11/0.22/0.98. Teacher reference 1.00/0 collisions/0 violations/
min sep 9.74; independent PD 0.00/collisions 1.00. Pilot replay noisy DAgger at
noise 0.2 seed 410150: 428 actions, exact. An extra 5-seed diagnostic
(`410150–410154`) trained clean 48-episode DAgger: 1.00 at 0/0.02/0.05 but
0.00 at 0.1/0.2, indicating extra clean data alone does not explain
high-noise improvement. Pilot gates: H1–H6 and H9–H10 pass; H7 noisy BC robust
and H8 noisy DAgger robust fail (partial recovery only). Formal design/gates
are unchanged and formal seeds are fresh.

## Method

- Task `world.drone.formation-convoy.v1` unchanged from 0224; formation radius
  ≤11.0 and corridor band ±20 every tick including reset; canonical collision
  radius 1.0; task success = world success and no formation/corridor violation.
- Noise contract per RFC 0052 (`noise_scale` in world-position units; 13
  continuous channels; deterministic Gaussian from `(seed, tick, 0x5EED)`;
  binary alive/visible untouched; no canonical state change).
- Clean control: default geometry 20 teacher + 2 × 20 DAgger episodes seeds
  31000/32000/33000, trained at noise 0.
- Noise-augmented condition: 48 teacher + 2 × 48 DAgger episodes cycling
  `{0.0, 0.05, 0.1, 0.2}` across episodes, same seeds blocks and MLP
  architecture (StandardScaler, 64×64, max_iter 300, sensor range 60).
- Evaluate clean BC/DAgger and noisy BC/DAgger on fresh seeds
  `420150–420169` at noise levels `{0.0, 0.02, 0.05, 0.1, 0.2}`; teacher and
  independent PD evaluated on true state as references.
- Replay noisy DAgger at max noise scale 0.2 on seed 420150; exact canonical
  state hash.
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
| H9 replay/hash | exact (noisy DAgger noise 0.2 seed 420150) |
| H10 cost | rows/episodes/levels/seconds reported |

## Freeze rule

- H1–H6 + H9–H10 pass with H7/H8 passing: full robust recovery claim valid; no
  benchmark freeze.
- H7/H8 fail: partial recovery only; report mixed result honestly and do not
  retune on formal seeds.
- H1/H2 fail: task/baseline invalid; stop.
- H3–H6 fail: recovery claim differs; report honestly.
- H9/H10 fail: determinism/reporting issue; fix before interpreting.
- Do not tune noise levels, noise channel scaling, episode budgets, features,
  gates, or formal seeds on test; do not retune 0225/0227.

## Do not

- Change canonical state/physics/collision or frozen `drone-v0.1`.
- Hide noise in renderer or mutate canonical state on observation.
- Freeze a benchmark or mix drone/factory scores.
