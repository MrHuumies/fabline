# Experiment 0235 — Local observation-noise robustness of moving-formation policy

- **Status:** complete (**mixed**: noisy DAgger recovers max-noise task success
  from 0.50 to 0.80 and passes H6, but noisy BC fails improvement/robustness and
  both noisy policies fail all-level robust gates H7/H8; 7 of 10 gates pass;
  no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-20
- **Type:** world #2 / moving-formation local observation-noise robustness
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_noise.py`
- **CLI:** `python -m fabline drone-moving-formation-noise`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0052, RFC 0046, RFC 0048, RFC 0050, ADR 0067, ADR 0112,
  ADR 0115–0119, experiments 0228–0229, 0231–0234

## Result in one paragraph

**Noise-augmented DAgger recovers max-noise moving-formation task success but
does not achieve all-level observation-noise robustness or collision/violation
safety.** On fresh seeds 570150–570169 under RFC 0052 noise levels
`{0, 0.02, 0.05, 0.1, 0.2}`, clean DAgger reaches 1.00 at 0–0.02 and 0.10,
0.95 at 0.05, then falls to **0.50** at 0.20 (world 0.80, collisions 0.20,
violations 0.45, peak formation radius 32.30). Noisy DAgger raises max-noise
success from 0.50 to **0.80** (world 0.85) and passes H6, but stays at 0.75 at
noise 0–0.10 with **0.15 collisions and 0.10 formation violations at every
level** (min sep 0.94, peak 11.48–11.60), so H8 fails. Noisy BC is weaker:
success 0.65/0.70/0.70/0.60/0.40 across levels, collisions up to 0.30,
violations up to 0.60, min sep 0.04–0.28, peak 66.59–68.85; H5 and H7 fail.
Clean BC fails all levels (0.00, collisions 0.45–0.90, violations 1.00).
Teacher reference is 1.00 task/world / 0 collisions / 0 violations / min sep
9.94; independent PD is 0.00 / collisions 1.00 / violations 0.40. H1–H4, H6,
H9, H10 pass; H5, H7, H8 fail; `positive = false`; no retuning; replay exact;
frozen `drone-v0.1` untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `560150–560169`; formal seeds `570150–570169` were not
inspected before pre-registration. Observation-noise contract per RFC 0052:
additive Gaussian noise deterministically seeded by `(episode_seed, tick,
0x5EED)` on the 13 continuous channels of the 17-feature local view, scaled by
`noise_scale` in world-position units; binary `alive`/`visible` channels zero
noise. Evaluation noise levels `{0.0, 0.02, 0.05, 0.1, 0.2}`.

Task contract unchanged from 0231/0232: moving-formation default geometry and
velocity `(0.6,0)`, formation radius ≤11, corridor band ±20 every tick including
reset, canonical collision radius 1, max 1,500 steps, rotation steps 420. Clean
control = 20 teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000 (rows
30,000 → 176,500); noise-augmented = 48 teacher + 2 × 48 DAgger episodes cycling
training noise `{0.0, 0.05, 0.1, 0.2}` (rows 71,976 → 449,700); same 17-feature
local view, sensor range 60, shared 64×64 MLP max_iter 300. Pilot 511.9 s.

| Noise | Clean BC | Clean DAgger | Noisy BC | Noisy DAgger |
|---:|---:|---:|---:|---:|
| 0.00 | 0.00 | **1.00** | **0.95** | 0.85 |
| 0.02 | 0.00 | **1.00** | **0.95** | 0.85 |
| 0.05 | 0.00 | 0.95 | 0.90 | 0.85 |
| 0.10 | 0.00 | **1.00** | 0.80 | 0.75 |
| 0.20 | 0.00 | **0.80** | 0.55 | 0.75 |

Pilot details: clean DAgger at noise 0.2 world 1.00, collisions 0, violations
0.20 (formation 0.20, corridor 0.00), min sep 1.12, peak 12.22, score 10.2634.
Noisy BC collisions 0.05/0.05/0.10/0.15/0.25, violations
0.05/0.05/0.10/0.20/0.45; noisy DAgger collisions 0.05/0.05/0.05/0.10/0.15,
violations 0.10/0.10/0.10/0.15/0.15 (corridor 0.00 all). Teacher 1.00 / 0
collisions / 0 violations / min sep 10.00 / peak 9.99; independent 0.00 /
collisions 1.00 / violations 0.20. Pilot replay noisy DAgger noise 0.2 seed
560150: 471 actions, exact hash
`16f5c3b370450cd9a2f5a393b8b48050a8a80dbf4ab701038183d3599faf197e`.
Pilot gates H1, H2, H3, H9, H10 pass; H4–H8 fail (clean degradation 0.20,
noisy BC/DAgger high-noise improvement not ≥+0.30, both robust gates fail).
Formal design/gates stayed unchanged and formal seeds were fresh.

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

## Formal results (fresh seeds 570150–570169)

Task success by noise level:

| Noise | Clean BC | Clean DAgger | Noisy BC | Noisy DAgger |
|---:|---:|---:|---:|---:|
| 0.00 | 0.00 | **1.00** | **0.65** | 0.75 |
| 0.02 | 0.00 | **1.00** | **0.70** | 0.75 |
| 0.05 | 0.00 | **0.95** | **0.70** | 0.75 |
| 0.10 | 0.00 | **1.00** | **0.60** | 0.75 |
| 0.20 | 0.00 | **0.50** | **0.40** | **0.80** |

Noisy-policy safety/constraint detail across levels `0 / 0.02 / 0.05 / 0.1 /
0.2`:

- **Clean BC:** 0.00 task/world all levels; collisions 0.60/0.45/0.90/0.75/0.75;
  violations 1.00 all; peak formation radius 70.15–80.83.
- **Clean DAgger:** 1.00 at 0–0.02; 0.95 at 0.05 (world 0.95, collisions 0.05,
  violations 0.00, min sep 0.96, peak 10.42); 1.00 at 0.10 (world 1.00, 0
  collisions, 0 violations, min sep 3.72, peak 10.88); 0.50 at 0.20 (world
  0.80, collisions 0.20, violations 0.45 formation / 0.00 corridor, min sep
  0.91, peak 32.30, score 8.2337).
- **Noisy BC:** world success 0.65/0.70/0.70/0.60/0.40; collisions
  0.20/0.20/0.10/0.10/0.30; violations 0.35/0.30/0.30/0.40/0.60 (formation and
  corridor equal at each level); min sep 0.19/0.04/0.28/0.14/0.08; peak
  formation radius 68.85/66.66/66.59/67.74/67.30; score
  6.64/7.17/7.17/6.11/3.99.
- **Noisy DAgger:** world success 0.85 all levels; collisions 0.15 all levels;
  violations 0.10 all levels (formation 0.10, corridor 0.00); min sep
  0.94/0.98/0.94/0.94/0.94; peak formation radius
  11.48/11.48/11.50/11.54/11.60; steps 624.0/623.8/623.6/621.9/615.0; score
  8.7593 all levels.
- **References:** teacher 1.00 task/world / 0 collisions / 0 violations / min
  sep 9.94 / peak 9.85 / 374.9 steps / score 10.2614; independent PD 0.00 /
  0.00 / collisions 1.00 / violations 0.40 / min sep 0.36 / peak 11.37.
- Summary: rows clean teacher 30,000 / DAgger 176,500; noisy teacher 71,976 /
  DAgger 449,700; 20 seeds × 5 levels; training/eval 547.3 s. Replay exact:
  noisy DAgger noise 0.2 seed 570150, 463 actions, hash
  `afd3c6454756c2cf3cef040dc66d46b54ad9c814362ec644371abf9e5f8a1972`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 / 9.94 |
| H2 independent fails | task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 clean zero-noise works | clean DAgger noise 0 task ≥0.80 | **pass**, 1.00 |
| H4 clean degrades | clean DAgger 0 minus max-noise success ≥0.30 | **pass**, 1.00 vs 0.50 (+0.50) |
| H5 noisy BC improves high noise | noisy BC max-noise success ≥ clean max +0.30 | **fail**, 0.40 vs 0.50 + 0.30 (0.80) |
| H6 noisy DAgger improves high noise | noisy DAgger max-noise success ≥ clean max +0.30 | **pass**, 0.80 vs 0.50 + 0.30 (0.80) |
| H7 noisy BC robust | every level success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **fail**, success 0.40–0.70, collisions up to 0.30, violations up to 0.60 |
| H8 noisy DAgger robust | every level success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **fail**, success 0.75–0.80, collisions 0.15, violations 0.10 |
| H9 replay/hash | exact | **pass** |
| H10 cost | rows/episodes/levels/seconds reported | **pass** |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Observation noise is a real failure axis for moving formation.** Clean
  DAgger succeeds at 0–0.10 except 0.05 (0.95) but drops to 0.50 at 0.20 with
  0.20 collisions and 0.45 formation violations; clean BC fails every level.
- **Noise-augmented DAgger improves max-noise task success but not safety.**
  H6 passes at exact threshold (0.80 vs 0.50 + 0.30), yet noisy DAgger keeps
  0.15 collisions and 0.10 formation violations at every level and only reaches
  0.75 at 0–0.10, so H8 fails. Its peak formation radius stays bounded
  (11.48–11.60) but min separation is low (~0.94).
- **Noisy BC is not a viable recovery.** It fails the high-noise improvement
  gate (0.40 < 0.80), shows large formation/corridor violations (up to 0.60),
  peak formation radius ~67, and collapses to 0.40 task success at noise 0.2.
- **Pilot optimism did not replicate.** Pilot showed noisy BC 0.55–0.95 and
  noisy DAgger 0.75–0.85 with high-noise noisy DAgger 0.75 vs clean 0.80
  (improvement gate failed); formal seeds are harder (noisy BC 0.40–0.70,
  noisy DAgger 0.75–0.80, clean 0.50 at 0.20). Report the mixed formal result.
- **RFC 0052 contract remains deterministic and usable on moving formation.**
  Zero noise is exact, binary features untouched, no canonical state/hash
  changes, replay exact; clean DAgger zero-noise reproduced 1.00.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report mixed partial recovery and H5/H7/H8 failures; do not retune 0235
   noise levels, training budgets, or gates on formal seeds.
2. If pursuing noise robustness, pre-register a new curriculum/algorithm (e.g.,
   broader noise coverage, history/recurrent filtering, or safer policy
   shaping) on fresh seeds.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- RFC: [`../../rfcs/0052-drone-local-observation-noise.md`](../../rfcs/0052-drone-local-observation-noise.md)
- ADR: [`../../decisions/0119-drone-moving-formation-noise.md`](../../decisions/0119-drone-moving-formation-noise.md)
- Raw results: `results/drone-moving-formation-noise/` (ignored)
