# ADR 0106 — Test geometry-shift robustness of the corridor local policy

- **Status:** accepted; **mixed** result (0222; H5 boundary-degradation gate
  fails, 8 of 9 gates pass); no gates lowered; no retuning; frozen
  `drone-v0.1` untouched; no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0050, ADR 0067, ADR 0104, ADR 0105,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-corridor-swap.md), experiments 0209/0212/0214,
  0220–0222

## Context

0221 validated a shared 17-feature local-view BC/DAgger policy on the default
four-drone corridor-swap geometry (formal seeds 270150–270169: teacher and
DAgger 1.00 success / 0 collisions / min sep 6.97). The earlier 0212 crossing
geometry audit showed boundary lanes can degrade learned local policies while
preserving safety. The corridor task needed an equivalent geometry-shift check.

A disclosed pilot on validation seeds 280150–280169 suggested interior shifts
stay at 1.00 while boundary lanes degrade (0.95 low, 0.70 high), motivating the
pre-registered six-variant formal experiment 0222 on fresh seeds
290150–290169.

## Decision

Add experiment/code 0222 with pre-registered gates:

- Train one shared local policy on default geometry exactly as 0221 (17
  features, sensor range 60, hidden 64×64, max_iter 300, 20 teacher + 2 × 20
  DAgger episodes seeds 31000/32000/33000, teacher settle radius 7).
- Evaluate six fixed variants (`default`, `narrow_lane`, `edge_lane_low`,
  `edge_lane_high`, `wide_x`, `far_start`) on fresh seeds 290150–290169 with
  independent PD, teacher, local BC, and final local DAgger.
- Pre-register H1–H9 including H5 boundary degradation (`mean edge ≤0.90` and
  `interior ≥ edge + 0.10`); report honestly without tuning on formal seeds.
- No world/task geometry changes, no collision-rule changes, frozen
  `drone-v0.1` untouched, no benchmark freeze.

## Consequences

- Formal 0222: teacher and local DAgger 1.00 on `default`, `narrow_lane`,
  `wide_x`, `far_start`; `edge_lane_low` DAgger 1.00; `edge_lane_high` DAgger
  0.85 (0 collisions, min sep 6.79, mean steps 625.7, final distance 2.88).
  Independent PD 0.00 / collisions 1.00 everywhere; local BC mean success
  0.0083.
- Mean edge success 0.925 vs interior 1.00 (gap 0.075): **H5 fails**. All six
  variants preserve collisions 0.00 and min separation ≥4.57 (H6 passes). H1,
  H2, H3, H4, H6, H7, H8, H9 pass; `positive = false`.
- Replay exact: default variant seed 290150, 472 actions, hash
  `bb54d97e7be0e5911640ee2a1fb12947302e5ee5fdda619e4a6205cb3f4cca74`.
- Training/eval 364.9 s; rows 34,316 → 189,592; 6 variants × 20 seeds.
- The pilot's larger boundary drop did not replicate on fresh seeds; formal
  boundary degradation is limited to `edge_lane_high` (0.85) and not confirmed
  at the pre-registered threshold. No retune/re-run on formal seeds.
- Frozen `drone-v0.1` is unchanged; corridor task remains outside the frozen
  benchmark.

## Alternatives

- **Lower H5 or re-run on formal seeds.** Rejected: would tune gates/seeds on
  test; report mixed result as-is.
- **Retrain with boundary coverage.** Deferred to a new pre-registration; not
  a rescue of 0222.
- **Promote corridor task to `drone-v0.1`.** Rejected: frozen benchmark is
  immutable; any promotion requires a future benchmark version.
