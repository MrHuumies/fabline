# ADR 0131 — Test combined geometry and sensor-range coverage for crossing-swap

- **Status:** accepted; **positive** (0247; all 10 gates pass; one local-view
  DAgger policy trained across 6 geometries × 5 sensor ranges reaches 0.9833
  mean success across the 6×3 eval grid, all combos ≥0.95 / 0 violations /
  min sep ≥8.64, vs control 0.3583 and augmented BC 0.2306; closes world #2
  item 55 for crossing-swap; no retuning; frozen `drone-v0.1` untouched; no
  benchmark freeze)
- **Date:** 2026-12-24
- **Related:** RFC 0049, RFC 0050, RFC 0046, ADR 0067, ADR 0085–0092,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-crossing-swap.md), experiments 0207–0215, 0247

## Context

0209/0210 covered geometry shifts for crossing-swap at fixed range 60;
0213/0214 covered sensor-range shifts on default geometry. World #2 roadmap
item 55 kept "combined geometry + range augmentation" open. The question was
whether one local-view DAgger policy across the 6 geometry variants × 5 sensor
ranges can close both mismatches simultaneously, evaluated on a 6-geometry ×
3-range grid (`{20,60,100}`), compared with the default-geometry range-60
control and augmented BC.

A pilot on validation seeds 840150–840169 trained control (default/60, 20+2×20
episodes) and augmented (90+2×90 episodes cycling 30 combos) policies.
Augmented mean 0.9694 with zero violations; control 0.3861; augmented BC
0.2778. Pilot gates passed after H5 was narrowed before pre-registration to
sensor-range mismatch only (0212 had already shown local default policy edge
geometry generalization at range 60). Formal pre-registration kept the
design/gates and fixed fresh seeds 850150–850169.

## Decision

Add experiment/code 0247 with:

- Task `world.drone.crossing-swap.v1` unchanged; separation_min 8.0; local
  11-feature observation; shared 64×64 MLP max_iter 300; train seed start
  31000.
- Control: default geometry, range 60, 20 teacher + 2 × 20 DAgger episodes.
- Augmented: 90 teacher + 2 × 90 DAgger episodes cycling 6 geometry variants ×
  5 sensor ranges `{20,40,60,80,100}` (3 episodes/combo/round); student uses
  the episode's geometry and range during DAgger.
- Evaluate teacher/independent per geometry and control/augmented BC/augmented
  DAgger on 6 geometries × eval ranges `{20,60,100}` over fresh seeds
  850150–850169; replay augmented DAgger default/range60 seed 850150.
- Pre-registered H1–H10 (teacher/independent, augmented all combos, control
  default works, control range-mismatch weak, augmented over control mismatch
  and all, augmented BC weak, replay/hash, cost); no task/world core changes,
  frozen `drone-v0.1` untouched, no benchmark freeze.

## Consequences

- Formal 0247: augmented all mean 0.9833; all 18 combos ≥0.95 (12 at 1.00 and
  6 at 0.95), 0.00 violations all, min sep 8.64–9.68; range-mismatch mean
  0.9875; mismatch
  (non-default/60) 0.9853.
- Control all mean 0.3583; range-mismatch mean 0.0542 (range20 all 0.00;
  range100 max 0.20); default/range60 1.00; mismatch mean 0.3206.
- Augmented BC all mean 0.2306 (range20 all 0.00; six combos ≤0.30).
- Teacher 1.00 / 0 violations all geometries; independent PD 0.00 / violations
  1.00 all.
- All 10 gates pass; `positive = true`. Replay exact: default/range60 seed
  850150, 301 actions, hash
  `3db40c7b1eb77dc80f1cf1cfab325ccd03c2c562bea9e7683735993c169b7b0c`.
- Rows control 74,506 / augmented teacher 53,396 / augmented DAgger 322,132;
  663.6 s.
- One combined geometry+range local policy closes both mismatches safely;
  closes item 55 for crossing-swap. Do not retune 0247. Frozen `drone-v0.1`
  unchanged; no benchmark freeze.

## Alternatives

- **Keep geometry and range augmentation separate.** Rejected: item 55 asked
  for combined augmentation; separate policies received stale range-60 or
  default-geometry training.
- **Evaluate all 5 ranges ×6 geometries.** Deferred: the pre-registered 6×3
  grid (`{20,60,100}`) covers mismatch extremes and nominal range while the
  training policy still sees all five ranges.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
