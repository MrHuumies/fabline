# Experiment 0228 — Local observation-noise robustness of formation-convoy policy

- **Status:** complete (**mixed**: partial high-noise recovery; H7/H8 full
  robust-recovery gates fail; 8 of 10 gates pass; no benchmark freeze; frozen
  `drone-v0.1` untouched)
- **Date:** 2026-12-18
- **Type:** world #2 / local observation-noise contract + noise-augmented BC/DAgger
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy_noise.py`
- **CLI:** `python -m fabline drone-formation-convoy-noise`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0052, RFC 0046, RFC 0050, ADR 0067, ADR 0108, ADR 0112,
  experiments 0203–0206, 0224–0225

## Result in one paragraph

**Noise-augmented BC/DAgger partially recovers high-noise formation-convoy
success, but full observation-noise robustness fails.** On fresh seeds
420150–420169 under RFC 0052 noise levels `{0, 0.02, 0.05, 0.1, 0.2}`,
clean-trained DAgger succeeds at noise 0–0.02 (1.00) and 0.05 (0.80), then
collapses at 0.1–0.2 (0.05–0.00 task success, 0.05–0.90 collisions,
0.95–0.90 violations). Noise-augmented training lifts max-noise (0.2) task
success from **0.00 to 0.45 (noisy BC)** and **0.60 (noisy DAgger)** with world
success 0.45/0.70, so H5/H6 improvement gates pass. However, all-level robust
gates **H7 noisy BC robust** and **H8 noisy DAgger robust** fail: noisy BC
success falls from 0.90 at noise 0 to 0.45 at 0.2, with collisions 0.05–0.35
and violations 0.10–0.55; noisy DAgger task success is 0.50–0.60 across all
levels with collisions 0.15–0.30 and violations 0.40–0.50 (world success
0.70–0.85). Teacher reference is 1.00 task/world, 0 collisions/violations, min
sep 9.28; independent PD 0.00 / collisions 1.00. Eight of ten gates pass;
`positive = false`; no retuning; replay exact; frozen `drone-v0.1` untouched; no
benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `410150–410169`; formal seeds `420150–420169` were not
inspected before pre-registration. Observation-noise contract per RFC 0052:
deterministic Gaussian noise from `(seed, tick, 0x5EED)` on 13 continuous
channels of the 17-feature local view, scaled by `noise_scale` in
world-position units; binary `alive`/`visible` channels unchanged.

Clean control: 20 teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000,
trained at noise 0 (rows 37,492 → 193,788). Noise-augmented: 48 teacher +
2 × 48 DAgger episodes cycling training noise `{0, 0.05, 0.1, 0.2}` (rows
89,972 → 370,708); same 64×64 MLP max_iter 300, sensor range 60, collision
radius 1. Pilot 513.5 s; evaluated clean/noisy BC/DAgger at five eval levels.
Pilot task success:

| Noise | Clean BC | Clean DAgger | Noisy BC | Noisy DAgger |
|---:|---:|---:|---:|---:|
| 0.00 | 0.05 | **1.00** | **0.95** | 0.75 |
| 0.02 | 0.05 | **1.00** | **0.95** | 0.70 |
| 0.05 | 0.00 | **0.80** | **0.95** | 0.70 |
| 0.10 | 0.00 | 0.00 | **0.90** | 0.70 |
| 0.20 | 0.00 | 0.00 | **0.70** | **0.75** |

Pilot noisy BC collisions 0.05/0/0/0/0, violations 0.05/0.05/0.05/0.10/0.30;
noisy DAgger collisions 0.10/0.10/0.15/0.15/0.15, violations
0.25/0.30/0.30/0.30/0.25. Teacher 1.00 / 0 collisions / 0 violations; independent
0.00 / collisions 1.00. Pilot H1–H6 and H9–H10 passed; H7/H8 failed (partial
recovery only). Formal design/gates stayed unchanged; formal seeds were fresh.
An extra 5-seed diagnostic (`410150–410154`) trained clean 48-episode DAgger:
1.00 at 0/0.02/0.05 but 0.00 at 0.1/0.2, indicating additional clean data
alone does not explain the high-noise improvement.

## Method

- Task `world.drone.formation-convoy.v1` unchanged from 0224; formation radius
  ≤11.0 and corridor band ±20 every tick including reset; canonical collision
  radius 1.0; task success = world success and no formation/corridor violation.
- RFC 0052 observation-noise contract: 17-feature local view, 13 continuous
  channels perturbed by deterministic Gaussian noise from `(seed, tick, 0x5EED)`
  scaled by `noise_scale` in world-position units; binary alive/visibility
  channels zero noise; `noise_scale=0` exact zero; no canonical state change.
- Clean control: default geometry 20 teacher + 2 × 20 DAgger episodes seeds
  31000/32000/33000, trained at noise 0.
- Noise-augmented condition: 48 teacher + 2 × 48 DAgger episodes cycling
  training noise `{0.0, 0.05, 0.1, 0.2}`, same architecture/seed blocks.
- Evaluate clean BC/DAgger and noisy BC/DAgger on fresh seeds 420150–420169 at
  noise `{0.0, 0.02, 0.05, 0.1, 0.2}`; teacher and independent PD on true state
  as references.
- Replay noisy DAgger at noise 0.2 seed 420150; exact canonical state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 420150–420169)

Task success by noise level:

| Noise | Clean BC | Clean DAgger | Noisy BC | Noisy DAgger |
|---:|---:|---:|---:|---:|
| 0.00 | 0.00 | **1.00** | **0.90** | 0.50 |
| 0.02 | 0.00 | **1.00** | **0.85** | 0.50 |
| 0.05 | 0.00 | **0.80** | **0.80** | 0.55 |
| 0.10 | 0.00 | 0.05 | **0.55** | 0.55 |
| 0.20 | 0.00 | 0.00 | **0.45** | **0.60** |

Noisy-policy safety/constraint detail across levels `0 / 0.02 / 0.05 / 0.1 /
0.2`:

- **Noisy BC:** world success 0.90/0.85/0.80/0.55/0.45; collisions
  0.05/0.05/0.15/0.35/0.20; violations 0.10/0.15/0.20/0.45/0.55 (formation
  0.10/0.15/0.20/0.45/0.55, corridor 0.10/0.15/0.20/0.40/0.55); min sep
  0.93/0.87/0.93/0.91/0.89; peak formation radius
  44.14/44.11/43.85/64.17/56.04; score
  9.34/8.83/8.33/5.74/4.74.
- **Noisy DAgger:** world success 0.75/0.75/0.85/0.85/0.70; collisions
  0.25/0.25/0.15/0.15/0.30; violations 0.50/0.50/0.45/0.45/0.40 (formation
  0.50/0.50/0.45/0.45/0.40, corridor 0.05/0.05/0.05/0.05/0.05); min sep
  0.34/0.12/0.96/0.20/0.35; peak formation radius
  46.80/48.24/52.87/50.87/51.02; score
  7.85/7.85/8.86/8.86/7.33.
- **Clean DAgger:** 1.00 at 0–0.02; 0.80 at 0.05 (world 1.00, collisions 0,
  violations 0.20, min sep 4.31, peak 12.19); 0.05 at 0.10 (world 0.40,
  collisions 0.05, violations 0.95, min sep 0.91); 0.00 at 0.20 (world 0.00,
  collisions 0.90, violations 0.90). Clean BC 0.00 all levels with collisions
  0.40–0.95 and violations 1.00.
- **References:** teacher 1.00 / 1.00 / 0 collisions / 0 violations / min sep
  9.28 / peak 8.94 / 469.1 steps / score 10.3718; independent PD 0.00 / 0.00
  / collisions 1.00 / violations 0.45 / min sep 0.38.
- Rows: clean teacher 37,492 / DAgger 193,788; noisy teacher 89,972 / DAgger
  370,708; training/eval 541.1 s. Replay exact: noisy DAgger noise 0.2 seed
  420150, 543 actions, hash
  `03eb00eed13fbcb1d3afa53c0872c0d6dfe91271826d91ccc6bd1f31abc2ff07`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 9.28 |
| H2 independent fails | task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 clean zero-noise works | clean DAgger noise 0 task ≥0.80 | **pass**, 1.00 |
| H4 clean degrades | clean DAgger 0 minus max-noise success ≥0.30 | **pass**, 1.00 vs 0.00 (+1.00) |
| H5 noisy BC improves high noise | noisy BC max-noise success ≥ clean max +0.30 | **pass**, 0.45 vs 0.00 (+0.45) |
| H6 noisy DAgger improves high noise | noisy DAgger max-noise success ≥ clean max +0.30 | **pass**, 0.60 vs 0.00 (+0.60) |
| H7 noisy BC robust | every level success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **fail**, success 0.45 at 0.2, collisions up to 0.35, violations up to 0.55 |
| H8 noisy DAgger robust | every level success ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **fail**, task 0.50–0.60 all levels, collisions up to 0.30, violations up to 0.50 |
| H9 replay/hash | exact | **pass** |
| H10 cost | rows/episodes/levels/seconds reported | **pass** |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Local observation noise is a real failure axis.** Clean 17-feature DAgger
  works at 0–0.02 noise, degrades at 0.05, and collapses at 0.1–0.2; clean BC
  fails at every level.
- **Noise augmentation recovers high-noise success only partially.** Both noisy
  BC and DAgger improve max-noise task success from 0.00 to 0.45–0.60 and pass
  the improvement gates, but neither reaches all-level ≥0.80 task success with
  ≤0.05 collisions/violations; formation-radius/corridor violations and
  collisions remain.
- **Pilot optimism did not fully replicate.** Pilot validation seeds showed
  noisy BC 0.70–0.95 and noisy DAgger 0.70–0.75; formal seeds are harder
  (noisy BC 0.45–0.90, noisy DAgger 0.50–0.60). Report the mixed formal result.
- **RFC 0052 noise contract is usable and deterministic.** Zero noise is exact,
  binary features stay untouched, no canonical state/hash changes, and replay
  is exact; clean DAgger zero-noise behavior reproduced 1.00.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report mixed partial recovery and H7/H8 failures; do not retune 0228 noise
   levels, training budgets, or gates on formal seeds.
2. If pursuing noise robustness, pre-register a new curriculum/algorithm (e.g.,
   broader noise coverage or history/recurrent filtering) on fresh seeds.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-formation-convoy.md`](../../tasks/drone-formation-convoy.md)
- RFC: [`../../rfcs/0052-drone-local-observation-noise.md`](../../rfcs/0052-drone-local-observation-noise.md)
- ADR: [`../../decisions/0112-drone-formation-convoy-noise.md`](../../decisions/0112-drone-formation-convoy-noise.md)
- Raw results: `results/drone-formation-convoy-noise/` (ignored)
