# ADR 0122 — Test wind robustness and wind-augmented DAgger for moving formation

- **Status:** accepted; **mixed** result (0238; 10 of 12 gates pass;
  wind-augmented DAgger 1.00 task/world success / 0 collisions / 0 violations on
  all nine trained+held-out wind variants, but H3 default control works fails
  at 0.90/0.10 collisions and H9 nonzero-wind improvement misses by 0.025;
  no retuning; frozen `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-21
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108, ADR 0115–0121,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0177–0179,
  0225, 0231–0238

## Context

Moving formation had task/baseline (0231–0232), geometry/velocity robustness
and coverage (0233–0234), observation-noise robustness (0235), and
actuation-delay robustness/coverage (0236–0237). Wind was already canonical in
`DroneConfig.wind` and tested on single-drone waypoint search (0177–0179), but
not on the multi-drone moving-formation policy. A wind robustness sweep with
x-axis wind-augmented training and held-out orthogonal/diagonal wind directions
was the next distinct axis without adding new mechanics or canonical state.

A disclosed pilot on validation seeds 620150–620169 trained 50 teacher + 2 × 50
DAgger episodes cycling five x-axis winds `{(0,0),(±0.2,0),(±0.4,0)}`.
Wind-augmented DAgger reached 1.00 on eight of nine variants (x_pos_high 0.90 /
0.10 collisions); held-out y/diagonal winds all 1.00; clean control nonzero
mean 0.675; pilot H3/H5/H7 failed. The pre-registration kept the gates and
fixed fresh formal seeds 630150–630169.

## Decision

Add experiment/code 0238 with:

- Task contract `world.drone.moving-formation.v1` unchanged from 0231/0232
  (target velocity `(0.6,0)`, formation radius `<=11.0`, corridor band ±20,
  canonical collision radius 1.0).
- Canonical wind (`DroneConfig.wind`, no new state/physics/default change);
  nine variants: training x-axis winds `(0,0)`, `(±0.2,0)`, `(±0.4,0)` and
  held-out `(0,±0.2)`, `(±0.2,±0.2)`.
- Control: 20 teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000 at wind
  0 (rows 30,000 → 176,500).
- Wind-augmented: 50 teacher + 2 × 50 DAgger episodes cycling five x-axis winds
  (10 per wind/round; rows 107,576 → 515,296), same 17-feature local view,
  sensor range 60, shared 64×64 MLP max_iter 300.
- Evaluate independent PD, teacher, control DAgger, wind BC, wind DAgger on all
  nine variants over fresh seeds 630150–630169; replay wind DAgger default seed
  630150.
- Pre-registered H1–H12 (teacher/independent references, control/wind default,
  trained-wind recovery, held-out transfer, collision safety, constraints,
  nonzero-wind improvement, wind over BC, replay/hash, cost); no task/world
  core changes, frozen `drone-v0.1` untouched, no benchmark freeze.

## Consequences

- Formal 0238: wind-augmented DAgger 1.00 task/world success / 0 collisions /
  0 formation and corridor violations at every variant; min sep 8.53–9.62;
  peak formation radius 9.80–10.54; steps 377.8–960.5; score 10.2615–10.2630.
  All five training x-axis winds and all four held-out y/diagonal winds reach
  1.00.
- Teacher 1.00 / 0 collisions / 0 violations / min sep 9.905 all variants;
  independent PD 0.00 / collisions 1.00 all.
- Control DAgger: default 0.90/0.90 with 0.10 collisions (H3 fails);
  x-axis winds 0.90–1.00 with collisions up to 0.10 (x_neg_high also 0.05
  formation violations); y_pos/diag_pos 1.00; y_neg/diag_neg 0.00 with
  collisions 1.00 and violations 0.05/0.15. Nonzero mean 0.7250; all mean
  0.7444.
- Wind BC mean 0.0222 (0.05/0.15 at two winds, collisions 0.30–1.00,
  violations 0.85–1.00).
- Summary: wind all mean 1.0000 vs control 0.7444 vs wind BC 0.0222; nonzero
  wind 1.0000 vs control 0.7250 (+0.275). H3 and H9 fail; other 10 gates pass;
  `positive = false`.
- Replay exact: wind DAgger default seed 630150, 376 actions, hash
  `546a97116ae91f37c5c38438128d8b4fb2fc2bdfb6a67037657cc04b7235d1d5`.
- Training/eval 757.6 s; rows control teacher 30,000 / DAgger 176,500; wind
  teacher 107,576 / DAgger 515,296; 20 seeds × 9 variants.
- Wind-augmented DAgger works across all wind variants; formal mixed outcome
  comes from the clean default control failing collision-safety H3 and the
  +0.30 nonzero improvement threshold H9 missing by 0.025 because control is
  still 0.725. Do not retune 0238. Frozen `drone-v0.1` unchanged; no benchmark
  freeze.

## Alternatives

- **Lower H9 threshold or H3 collision threshold to force pass.** Rejected:
  would tune gates on test; report mixed honestly.
- **Avoid held-out wind directions.** Rejected: held-out y/diagonal transfer is
  the distinct generalization claim; kept excluded from training.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
