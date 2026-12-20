# ADR 0119 — Test local observation-noise robustness of moving-formation policy

- **Status:** accepted; **mixed** result (0235; noisy DAgger recovers max-noise
  task success 0.50→0.80 and passes H6, but noisy BC fails H5/H7 and both noisy
  policies fail all-level robust gates H7/H8; 7 of 10 gates pass; no gates
  lowered; no retuning; frozen `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-20
- **Related:** RFC 0052, RFC 0046, RFC 0048, RFC 0050, ADR 0067, ADR 0112,
  ADR 0115–0118, [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0228–0229,
  0231–0235

## Context

0232 established a shared 17-feature local-view moving-formation DAgger
baseline matching the moving teacher on default geometry/velocity; 0233 found
geometry/target-velocity brittleness and 0234 recovered it with coverage
DAgger. Observation-noise robustness had not been tested on the moving task,
although RFC 0052 defined a deterministic local observation-noise contract and
0228/0229 tested it on static formation convoy. The natural next axis was to
apply the same contract to the moving-formation policy and test clean vs
noise-augmented BC/DAgger.

A disclosed pilot on validation seeds 560150–560169 showed clean DAgger at
1.00 for noise 0–0.02 and 0.10, 0.95 at 0.05, 0.80 at 0.20; noisy BC
0.55–0.95; noisy DAgger 0.75–0.85. Pilot gates H1, H2, H3, H9, H10 passed;
H4–H8 failed. The formal pre-registration fixed fresh seeds 570150–570169, the
same noise levels/budgets, and unchanged gates.

## Decision

Add experiment/code 0235 with:

- Task contract `world.drone.moving-formation.v1` unchanged from 0231/0232
  (RFC 0048 target velocity `(0.6,0)`, formation radius `<=11.0`, corridor band
  ±20, canonical collision radius 1.0).
- RFC 0052 deterministic observation-noise contract on the 17-feature local
  view: additive Gaussian noise from `(seed, tick, 0x5EED)` on the 13
  continuous channels, scaled by `noise_scale` in world-position units; binary
  alive/visibility channels zero; `noise_scale=0` exact zero; no canonical
  state/hash change.
- Clean control: default moving task 20 teacher + 2 × 20 DAgger episodes seeds
  31000/32000/33000 at noise 0.
- Noise-augmented condition: 48 teacher + 2 × 48 DAgger episodes cycling
  training noise `{0.0, 0.05, 0.1, 0.2}`, same 17-feature local view, sensor
  range 60, shared 64×64 MLP max_iter 300.
- Evaluate clean/noisy BC/DAgger at noise `{0.0, 0.02, 0.05, 0.1, 0.2}` on
  fresh formal seeds 570150–570169; teacher/independent true-state references;
  replay noisy DAgger at noise 0.2 seed 570150.
- Pre-registered H1–H10 (teacher robust, independent fails, clean zero-noise
  works, clean degrades, noisy BC/DAgger improve high noise, noisy BC/DAgger
  all-level robust, replay/hash, cost); no task/world core changes, frozen
  `drone-v0.1` untouched, no benchmark freeze.

## Consequences

- Formal 0235: clean DAgger 1.00 at noise 0–0.02, 0.95 at 0.05, 1.00 at 0.10,
  then 0.50 at 0.20 (world 0.80, collisions 0.20, violations 0.45 formation /
  0.00 corridor, min sep 0.91, peak 32.30). Clean BC 0.00 all levels
  (collisions 0.45–0.90, violations 1.00).
- Noisy BC task success 0.65/0.70/0.70/0.60/0.40 across levels 0–0.2,
  collisions 0.10–0.30, violations 0.30–0.60 (formation and corridor),
  min sep 0.04–0.28, peak 66.59–68.85, score 3.99–7.17.
- Noisy DAgger task success 0.75/0.75/0.75/0.75/0.80 (world 0.85 all levels),
  collisions 0.15 all levels, violations 0.10 all levels (formation 0.10,
  corridor 0.00), min sep 0.94–0.98, peak 11.48–11.60, score 8.7593 all
  levels.
- Teacher 1.00 / 0 collisions / 0 violations / min sep 9.94 / peak 9.85;
  independent PD 0.00 / collisions 1.00 / violations 0.40.
- H1–H4, H6, H9, H10 pass; **H5 noisy BC improves high noise, H7 noisy BC
  robust, H8 noisy DAgger robust fail**; `positive = false`.
- Replay exact: noisy DAgger noise 0.2 seed 570150, 463 actions, hash
  `afd3c6454756c2cf3cef040dc66d46b54ad9c814362ec644371abf9e5f8a1972`.
- Training/eval 547.3 s; rows clean teacher 30,000 / DAgger 176,500; noisy
  teacher 71,976 / DAgger 449,700; 20 seeds × 5 levels.
- Noise augmentation partially recovers max-noise success but not all-level
  success/safety; report mixed and do not retune 0235. Frozen `drone-v0.1`
  unchanged; no benchmark freeze.

## Alternatives

- **Lower noise levels or H7/H8 gates to force pass.** Rejected: would tune
  test conditions/gates; report mixed partial recovery as-is.
- **Increase episode budget or add history filtering in the same slice.**
  Deferred to a new pre-registration; 0235 uses the pre-registered budgets.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable;
  any promotion requires a future benchmark version.
