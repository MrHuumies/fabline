# ADR 0107 — Test geometry-coverage DAgger for the corridor local policy

- **Status:** accepted; **mixed** result (0223; H6 held-out transfer gate
  fails, 9 of 10 gates pass); coverage fixes training boundary variants but
  drops on held-out `compact_x`; no gates lowered; no retuning; frozen
  `drone-v0.1` untouched; no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0050, ADR 0067, ADR 0104, ADR 0105, ADR 0106,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-corridor-swap.md), experiments 0209/0210,
  0220–0223

## Context

0222 tested the default-geometry corridor local DAgger policy across six
geometry variants and was mixed: interior and `edge_lane_low` stayed at 1.00,
`edge_lane_high` dropped to 0.85, safety held, and the pre-registered boundary
degradation gate failed. The earlier crossing line (0209 → 0210) showed
geometry-coverage DAgger can recover boundary-lane weakness. The corridor task
needed the equivalent test, plus a held-out geometry shift to distinguish
transfer from fitting the training variants.

A disclosed pilot on validation seeds 300150–300169 (six training variants
plus three held-out shifts: unseen low/high lane bands and a compact-x shape)
showed coverage DAgger improved `edge_lane_high` 0.85 → 0.95 (edge mean +0.05)
with zero collisions, but dropped to 0.40 on held-out `heldout_compact_x`
(control 0.85); H5 and H6 failed on the pilot. The pre-registration kept the
design and gates unchanged and fixed fresh formal seeds 310150–310169.

## Decision

Add experiment/code 0223 with pre-registered gates:

- Control policy: 0221/0222 protocol on default geometry only — 20 teacher +
  2 × 20 DAgger episodes seeds 31000/32000/33000.
- Coverage policy: 48 teacher + 2 × 48 DAgger episodes cycling across the six
  0222 training variants, same 17-feature local view, sensor range 60, shared
  64×64 MLP max_iter 300, teacher settle radius 7, collision radius 1.
- Held-out variants: `heldout_lane_low` (lane y 24–36), `heldout_lane_high`
  (lane y 64–76), `heldout_compact_x` (default lane; x ranges 12–20 / 28–36 /
  64–72 / 80–88).
- Pre-registered H1–H10; evaluate all training and held-out variants with
  independent PD, teacher, control DAgger, coverage BC, coverage DAgger on fresh
  seeds 310150–310169; replay coverage DAgger on default seed 310150.
- No world/task geometry changes, no collision-rule changes, frozen
  `drone-v0.1` untouched, no benchmark freeze.

## Consequences

- Formal 0223: coverage DAgger is 1.00 success / 0 collisions on all six
  training variants (edge_lane_high 0.60 → 1.00; edge mean 0.80 → 1.00, +0.20)
  and on both lane held-outs; `heldout_compact_x` is **0.30** vs control 0.90.
  Teacher 1.00 / 0 collisions everywhere; independent 0.00 / collisions 1.00.
  Coverage BC mean success 0.3056; coverage DAgger mean 0.9222.
- **H6 fails** (`heldout_compact_x` 0.30 < 0.80); H1–H5 and H7–H10 pass.
  `positive = false`. All coverage variants preserve 0 collisions and min
  separation ≥6.51.
- Replay exact: default variant seed 310150, 443 actions, hash
  `64ba045d296d1803fc921742cd322182dd238b1b3594aeace2d83bfb78f4a7e1`.
- Training/eval 744.4 s; rows control 34,316/189,592, coverage 82,872/387,404;
  6 training + 3 held-out variants × 20 seeds.
- Coverage curriculum fixes boundary completion on training and lane shifts,
  but does not transfer to the held-out compact-x shape; BC remains weak and
  unsafe. No retune/re-run on formal seeds.
- Frozen `drone-v0.1` is unchanged; corridor task remains outside the frozen
  benchmark.

## Alternatives

- **Lower H6 or add `compact_x` to training and rerun.** Rejected: would tune
  gates/training on test; report mixed transfer result as-is.
- **Change held-out set or thresholds after pilot.** Rejected: pilot results
  were disclosed in the pre-registration and the formal design stayed fixed.
- **Promote corridor task to `drone-v0.1`.** Rejected: frozen benchmark is
  immutable; any promotion requires a future benchmark version.
