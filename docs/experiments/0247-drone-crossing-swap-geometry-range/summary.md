# Experiment 0247 — Combined geometry and sensor-range coverage DAgger for crossing-swap

- **Status:** complete (**positive**: all 10 gates pass; one local-view DAgger
  policy trained across 6 geometries × 5 sensor ranges reaches 0.9833 mean
  success across the 6×3 eval grid (all combos ≥0.95, zero violations, min sep
  ≥8.64) vs control 0.3583 and augmented BC 0.2306; closes world #2 item 55;
  no retuning; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-24
- **Type:** world #2 / combined geometry + sensor-range coverage DAgger
- **Task:** `world.drone.crossing-swap.v1` (local-observation view)
- **Code:** `src/fabline/harness/drone_crossing_swap_geometry_range.py`
- **CLI:** `python -m fabline drone-crossing-swap-geometry-range`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0049, RFC 0050, RFC 0046, ADR 0067, ADR 0085–0092,
  ADR 0131, experiments 0207–0215, 0246

## Result in one paragraph

**Combining geometry and sensor-range coverage in one local-view DAgger policy
closes both mismatches together.** On fresh seeds 850150–850169, augmented
DAgger (90 teacher + 2 × 90 DAgger episodes cycling 6 geometries × 5 sensor
ranges `{20,40,60,80,100}`, 53,396 teacher → 322,132 DAgger rows) reaches mean
**0.9833** task success over the 18 eval combos (6 geometries × ranges
`{20,60,100}`), with **0.00 violations on every combo and min separation
8.64–9.68**. Every combo is ≥0.95: default 1.00/0.95/0.95 (20/60/100),
narrow_lane 1.00/0.95/0.95, edge_lane_low 1.00/1.00/1.00, edge_lane_high
1.00/0.95/0.95, wide_x 1.00/1.00/1.00, far_start 1.00/1.00/1.00. Control
(default geometry range 60, 74,506 rows) averages **0.3583** overall,
**0.3206** on mismatch combos, and **0.0542** on range-mismatch combos (range
20 all 0.00; range 100 0.00–0.25). Augmented BC averages **0.2306** (range 20
all 0.00; six combos ≤0.30). Range-mismatch augmented mean is **0.9875** vs
control 0.0542. Teacher is 1.00 / 0 violations all geometries; independent PD
is 0.00 / violations 1.00 all. Replay exact (default/range60 seed 850150, 301
actions, hash
`3db40c7b1eb77dc80f1cf1cfab325ccd03c2c562bea9e7683735993c169b7b0c`);
`positive = true`; no retuning; frozen `drone-v0.1` untouched; no benchmark
freeze.

## Pilot (disclosed)

Pilot validation seeds `840150–840169`; formal seeds `850150–850169` were not
inspected before pre-registration. Task contract `world.drone.crossing-swap.v1`
(separation_min 8.0; task success = world success and no violation); local
observation 11 features/drone; shared 64×64 MLP max_iter 300; train seed start
31000. Control: default geometry/range60, 20 teacher + 2 × 20 DAgger episodes.
Augmented: 90 teacher + 2 × 90 DAgger episodes cycling 6 geometries × 5 sensor
ranges. Pilot 600.8 s.

| Geometry | Control 20/60/100 | Aug BC 20/60/100 | Aug DAgger 20/60/100 | Viol | Min sep |
|---|---|---|---|---|---|
| default | 0.00/1.00/0.35 | 0.00/0.40/0.80 | 1.00/0.90/0.90 | 0.00 | 9.53 |
| narrow_lane | 0.00/1.00/0.50 | 0.00/0.35/0.80 | 1.00/0.90/0.90 | 0.00 | 9.51 |
| edge_lane_low | 0.00/0.90/0.35 | 0.00/0.50/0.80 | 1.00/1.00/1.00 | 0.00 | 9.56 |
| edge_lane_high | 0.00/0.85/0.00 | 0.00/0.10/0.90 | 1.00/0.95/0.90 | 0.00 | 9.49 |
| wide_x | 0.00/1.00/0.00 | 0.00/0.00/0.35 | 1.00/1.00/1.00 | 0.00 | 8.69 |
| far_start | 0.00/1.00/0.00 | 0.00/0.00/0.00 | 1.00/1.00/1.00 | 0.00 | 8.61 |

Pilot summary: augmented all mean 0.9694, control all 0.3861, control
mismatch 0.3500, augmented mismatch 0.9735, augmented BC 0.2778; all
violations 0.00, min sep ≥8.605. Pilot replay default/range60 seed 840150:
295 actions, hash
`93f2890b050af991a3a713f2d008cbbfd03b1203f5113c9d795f97f252d4f5d5`.
Pilot final gates all pass (H5 was narrowed before pre-registration to
sensor-range mismatch only because 0212 showed local geometry generalization at
range 60; disclosed in preregistration).

## Method

- Task `world.drone.crossing-swap.v1` unchanged; separation_min 8.0; local
  11-feature observation; shared 64×64 MLP max_iter 300, train seed start
  31000.
- Control: default geometry/range60, 20 teacher + 2 × 20 DAgger episodes
  (74,506 rows final).
- Augmented: 90 teacher + 2 × 90 DAgger episodes cycling 6 geometry variants
  (default, narrow_lane, edge_lane_low, edge_lane_high, wide_x, far_start) × 5
  sensor ranges `{20,40,60,80,100}` (3 episodes/combo/round); student uses
  episode geometry/range during DAgger (53,396 teacher → 322,132 final rows).
- Evaluate teacher/independent per geometry and control/augmented BC/augmented
  DAgger on 6 geometries × eval ranges `{20,60,100}` over fresh seeds
  850150–850169; replay augmented DAgger default/range60 seed 850150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 850150–850169)

Rows: control 74,506 / augmented teacher 53,396 / augmented DAgger 322,132;
18 combos × 20 seeds; 663.6 s. Replay exact: default/range60 seed 850150, 301
actions, hash
`3db40c7b1eb77dc80f1cf1cfab325ccd03c2c562bea9e7683735993c169b7b0c`.

| Geometry | Range | Control | Aug BC | Aug DAgger | Viol | Min sep |
|---|---:|---:|---:|---:|---:|---:|
| default | 20 | 0.00 | 0.00 | 1.00 | 0.00 | 9.63 |
| default | 60 | 1.00 | 0.25 | 0.95 | 0.00 | 9.64 |
| default | 100 | 0.20 | 0.75 | 0.95 | 0.00 | 9.61 |
| narrow_lane | 20 | 0.00 | 0.00 | 1.00 | 0.00 | 9.62 |
| narrow_lane | 60 | 1.00 | 0.30 | 0.95 | 0.00 | 9.64 |
| narrow_lane | 100 | 0.20 | 0.75 | 0.95 | 0.00 | 9.60 |
| edge_lane_low | 20 | 0.00 | 0.00 | 1.00 | 0.00 | 9.68 |
| edge_lane_low | 60 | 0.90 | 0.30 | 1.00 | 0.00 | 9.68 |
| edge_lane_low | 100 | 0.25 | 0.70 | 1.00 | 0.00 | 9.64 |
| edge_lane_high | 20 | 0.00 | 0.00 | 1.00 | 0.00 | 9.60 |
| edge_lane_high | 60 | 0.90 | 0.05 | 0.95 | 0.00 | 9.63 |
| edge_lane_high | 100 | 0.00 | 0.80 | 0.95 | 0.00 | 9.59 |
| wide_x | 20 | 0.00 | 0.00 | 1.00 | 0.00 | 8.80 |
| wide_x | 60 | 1.00 | 0.00 | 1.00 | 0.00 | 8.91 |
| wide_x | 100 | 0.00 | 0.25 | 1.00 | 0.00 | 8.76 |
| far_start | 20 | 0.00 | 0.00 | 1.00 | 0.00 | 8.65 |
| far_start | 60 | 1.00 | 0.00 | 1.00 | 0.00 | 8.79 |
| far_start | 100 | 0.00 | 0.00 | 1.00 | 0.00 | 8.64 |

- Teacher 1.00 / 0 violations all geometries (min sep 8.91–9.74); independent
  PD 0.00 / violations 1.00 all (min sep 0.00–0.01).
- Augmented DAgger: 0.9833 all mean; range-mismatch mean 0.9875; mismatch
  (all non-default/60 combos) 0.9853; all 18 combos ≥0.95 (12 at 1.00, six at
  0.95); 0 violations; min sep 8.64–9.68.
- Control: all mean 0.3583; range-mismatch mean 0.0542 (max 0.20); mismatch
  mean 0.3206; default/range60 1.00.
- Augmented BC: all mean 0.2306 (range20 all 0.00; range100 0.00–0.80; six
  combos ≤0.30).
- Summary: augmented-over-control all +0.6250; mismatch +0.6647;
  range-mismatch +0.9333.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every geometry teacher task ≥0.80, violations ≤0.05 | pass, 1.00 / 0.00 |
| H2 independent fails | every geometry independent task ≤0.20, violations ≥0.80 | pass, 0.00 / 1.00 |
| H3 augmented all combos | every geometry×range combo task ≥0.80, violations ≤0.05, min sep ≥8 | pass, all ≥0.95 / 0.00 / ≥8.64 |
| H4 control default/range60 works | default/range60 control task ≥0.80, violations ≤0.05, min sep ≥8 | pass, 1.00 / 0.00 / ≥8 |
| H5 control range-mismatch weak | every range≠60 combo control ≤0.70 and mean ≤0.40 | pass, max 0.25 / mean 0.0542 |
| H6 augmented over control mismatch | mean augmented over non-default/60 combos ≥ control +0.30 | pass, 0.9853 vs 0.3206 (+0.6647) |
| H7 augmented over control all | mean augmented over 18 combos ≥ control +0.30 | pass, 0.9833 vs 0.3583 (+0.6250) |
| H8 augmented BC weak | mean augmented BC ≤0.40 | pass, 0.2306 |
| H9 replay/hash | exact (default/range60 seed 850150) | pass |
| H10 cost | rows/episodes/geometries/ranges/combos/seconds reported | pass |

`positive = true`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Combined geometry+range coverage closes both mismatches together.** One
  policy reaches 0.9833 mean and ≥0.95 on all 18 combos with zero violations
  and min sep ≥8.64, including all edge-lane and range-20/100 combos.
- **Control still fails range mismatch and edge geometry.** Default/range60
  control is 1.00, but overall 0.3583 and range-mismatch 0.0542 (range20 all
  0.00; range100 ≤0.25); edge lanes at range60 remain 0.90/0.90.
- **DAgger remains necessary.** Augmented BC averages 0.2306 with zero success
  at range20 and six combos ≤0.30.
- **Pilot vs formal.** Pilot augmented mean 0.9694 vs formal 0.9833; both
  pass all final gates with zero violations.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze. This closes world #2 open item 55 for crossing-swap.

## Next

1. Report positive combined geometry+range coverage and close item 55 for
   crossing-swap; do not retune 0247 or 0207–0215.
2. Remaining world #2 axes: noise-history/recurrent filtering, structured/
   alternative offline recovery algorithms, clean/noise curricula,
   event-focused/nonlinear dynamics, assignment, and 3D scope decisions.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-crossing-swap.md`](../../tasks/drone-crossing-swap.md)
- RFCs: [`../../rfcs/0049-drone-separation.md`](../../rfcs/0049-drone-separation.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- ADR: [`../../decisions/0131-drone-crossing-swap-geometry-range.md`](../../decisions/0131-drone-crossing-swap-geometry-range.md)
- Raw results: `results/drone-crossing-swap-geometry-range/` (ignored)
