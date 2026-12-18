# ADR 0112 — Add deterministic drone local observation-noise contract and test 0228

- **Status:** accepted; **mixed** result (0228; partial high-noise recovery,
  H7/H8 all-level robust gates fail, 8 of 10 gates pass); RFC 0052 noise
  contract deterministic and usable; no gates lowered; no retuning; frozen
  `drone-v0.1` untouched; no benchmark freeze
- **Date:** 2026-12-18
- **Related:** RFC 0052, RFC 0046, RFC 0050, ADR 0067, ADR 0108, ADR 0111,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-formation-convoy.md), experiments 0203–0206,
  0224–0228

## Context

The drone world had wind robustness, sensor-range sweeps, and report-precision
noise studies, but no local control observation-noise contract. Exact local
views may be brittle to sensor perturbations, and the world card lists
sensor-noise coverage as open. The formation-convoy local DAgger policy (0225)
provided a clean baseline for testing observation-noise sensitivity and
noise-augmented BC/DAgger training.

## Decision

Add RFC 0052 and experiment/code 0228:

- RFC 0052 deterministic observation-noise contract on the 17-feature local
  view: additive Gaussian noise from `numpy.random.default_rng([seed, tick,
  0x5EED])` on the 13 continuous channels, scaled by `noise_scale` in
  world-position units; binary `alive`/`visible` channels receive zero noise;
  `noise_scale=0` exact zero; no canonical state/physics/hash change, no global
  RNG, no hidden policy state; recorded actions replay exactly.
- Clean control: default formation geometry, 20 teacher + 2 × 20 DAgger
  episodes seeds 31000/32000/33000 at noise 0 (rows 37,492 → 193,788).
- Noise-augmented condition: 48 teacher + 2 × 48 DAgger episodes cycling
  training noise `{0.0, 0.05, 0.1, 0.2}` (rows 89,972 → 370,708), same
  17-feature local view, sensor range 60, shared 64×64 MLP max_iter 300,
  canonical collision radius 1.
- Evaluate clean/noisy BC/DAgger at noise `{0.0, 0.02, 0.05, 0.1, 0.2}` on
  fresh formal seeds 420150–420169; teacher/independent true-state references;
  replay noisy DAgger at noise 0.2 seed 420150.
- Pre-registered H1–H10 (teacher robust, independent fails, clean zero-noise
  works, clean degrades, noisy BC/DAgger improve high noise, noisy BC/DAgger
  all-level robust, replay/hash, cost); no task/world core changes, frozen
  `drone-v0.1` untouched, no benchmark freeze.

## Consequences

- Formal 0228: clean DAgger 1.00 at noise 0–0.02, 0.80 at 0.05, 0.05 at 0.10,
  0.00 at 0.20; clean BC 0.00 all levels. Noisy BC task success
  0.90/0.85/0.80/0.55/0.45 across levels 0–0.2 with collisions up to 0.35,
  violations up to 0.55, min sep 0.87–0.93; noisy DAgger task success
  0.50/0.50/0.55/0.55/0.60 with collisions up to 0.30, violations up to 0.50,
  world success 0.70–0.85. Teacher 1.00 / 0 / 0 / min sep 9.28; independent
  0.00 / collisions 1.00.
- H1–H6 and H9–H10 pass; **H7 noisy BC robust and H8 noisy DAgger robust
  fail**; `positive = false`.
- Replay exact: noisy DAgger noise 0.2 seed 420150, 543 actions, hash
  `03eb00eed13fbcb1d3afa53c0872c0d6dfe91271826d91ccc6bd1f31abc2ff07`.
- Training/eval 541.1 s; 20 seeds × 5 levels; pilot 410150–410169 showed
  partial recovery, formal seeds were harder; extra 5-seed clean-48 diagnostic
  still failed at noise 0.1–0.2.
- Noise augmentation partially recovers high-noise success but not all-level
  safety/constraints; report mixed and do not retune 0228. Frozen
  `drone-v0.1` unchanged; no benchmark freeze.

## Alternatives

- **Lower noise levels or H7/H8 gates to force pass.** Rejected: would tune
  test conditions/gates; report mixed partial recovery as-is.
- **Increase episode budget and rerun.** Deferred to a new pre-registration;
  0228 uses the pre-registered 48-episode noisy budget and 20-episode clean
  control. An extra 5-seed clean-48 diagnostic confirmed clean data alone does
  not recover high noise.
- **Add history/recurrent noise filtering in the same slice.** Deferred;
  requires a new method pre-registration.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable;
  any promotion requires a future benchmark version.
