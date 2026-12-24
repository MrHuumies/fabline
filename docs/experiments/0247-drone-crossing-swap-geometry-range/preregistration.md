# Experiment 0247 — Combined geometry and sensor-range coverage DAgger for crossing-swap

- **Status:** preregistered
- **Date:** 2026-12-24
- **Type:** world #2 / combined geometry + sensor-range coverage DAgger
- **Task:** `world.drone.crossing-swap.v1` (local-observation view)
- **Code:** `src/fabline/harness/drone_crossing_swap_geometry_range.py`
- **CLI:** `python -m fabline drone-crossing-swap-geometry-range`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0049, RFC 0050, RFC 0046, ADR 0067, ADR 0085–0092,
  experiments 0207–0215, 0246

## Question

Does one local-view DAgger policy trained across the combined geometry and
sensor-range grid (6 geometry variants × 5 sensor ranges = 30 training combos)
achieve safe crossing-swap separation across the 6×3 evaluation grid
(`sensor_ranges {20,60,100}`), closing both geometry and sensor-range
mismatches together (world #2 item 55), compared with the default-geometry
range-60 control and augmented BC?

## Pilot (disclosed)

Pilot validation seeds `840150–840169`; formal seeds `850150–850169` were not
inspected before pre-registration. Task contract `world.drone.crossing-swap.v1`
(separation_min 8.0; task success = world success and no violation); local
observation 11 features/drone; shared 64×64 MLP max_iter 300; train seed start
31000. Control: default geometry, sensor range 60, 20 teacher + 2 × 20 DAgger
episodes (74,506 rows). Augmented: 90 teacher + 2 × 90 DAgger episodes cycling
6 geometry variants × 5 sensor ranges `{20,40,60,80,100}` (53,396 teacher rows
→ 322,132 DAgger rows). Eval grid: 6 geometries × eval ranges `{20,60,100}`
= 18 combos × 20 seeds; teacher/independent per geometry; pilot 600.8 s.

| Geometry | Control 20/60/100 | Aug BC 20/60/100 | Aug DAgger 20/60/100 | Viol | Min sep |
|---|---|---|---|---|---|
| default | 0.00/1.00/0.35 | 0.00/0.40/0.80 | 1.00/0.90/0.90 | 0.00 | 9.53 |
| narrow_lane | 0.00/1.00/0.50 | 0.00/0.35/0.80 | 1.00/0.90/0.90 | 0.00 | 9.51 |
| edge_lane_low | 0.00/0.90/0.35 | 0.00/0.50/0.80 | 1.00/1.00/1.00 | 0.00 | 9.56 |
| edge_lane_high | 0.00/0.85/0.00 | 0.00/0.10/0.90 | 1.00/0.95/0.90 | 0.00 | 9.49 |
| wide_x | 0.00/1.00/0.00 | 0.00/0.00/0.35 | 1.00/1.00/1.00 | 0.00 | 8.69 |
| far_start | 0.00/1.00/0.00 | 0.00/0.00/0.00 | 1.00/1.00/1.00 | 0.00 | 8.61 |

Pilot summary: augmented all mean 0.9694, control all mean 0.3861, control
mismatch mean 0.3500, augmented mismatch mean 0.9735, augmented BC mean
0.2778; all violations 0.00 and min sep ≥8.605; teacher 1.00/violations 0.00
and independent 0.00/violations 1.00 across geometries. Pilot replay
augmented DAgger default geometry range60 seed 840150: 295 actions, exact hash
`93f2890b050af991a3a713f2d008cbbfd03b1203f5113c9d795f97f252d4f5d5`.
Pilot satisfies all final gates.

**Gate disclosure:** the provisional H5 wording counted edge-lane range-60
control as mismatch; 0212 already showed the local-view default policy
generalizes to edge lanes at range 60 (pilot control 0.90/0.85 there). Before
pre-registration H5 was narrowed to sensor-range mismatch only (every
range≠60 combo control ≤0.70 and mean ≤0.40); pilot range-mismatch control is
mean 0.10 / max 0.50 and augmented range-mismatch mean 0.975.

## Method

- Task `world.drone.crossing-swap.v1` unchanged; separation_min 8.0; local
  11-feature observation; shared 64×64 MLP max_iter 300, train seed start
  31000.
- Control: default geometry, range60, 20 teacher + 2 × 20 DAgger episodes.
- Augmented: 90 teacher + 2 × 90 DAgger episodes cycling 6 geometry variants
  (default, narrow_lane, edge_lane_low, edge_lane_high, wide_x, far_start) × 5
  sensor ranges `{20,40,60,80,100}` (3 episodes/combo/round); during DAgger
  the student uses the episode's geometry and sensor range.
- Evaluate independent PD and teacher per geometry; control DAgger, augmented
  BC, and augmented DAgger on 6 geometries × eval ranges `{20,60,100}` over
  fresh seeds `850150–850169`; replay augmented DAgger default/range60 seed
  850150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every geometry teacher task ≥0.80, violations ≤0.05 |
| H2 independent fails | every geometry independent task ≤0.20, violations ≥0.80 |
| H3 augmented all combos | every eval geometry×range combo augmented DAgger task ≥0.80, violations ≤0.05, min sep ≥8 |
| H4 control default/range60 works | default geometry range60 control task ≥0.80, violations ≤0.05, min sep ≥8 |
| H5 control range-mismatch weak | every eval range≠60 combo control task ≤0.70 and mean over range-mismatch combos ≤0.40 |
| H6 augmented over control mismatch | mean augmented DAgger over all non-(default,60) combos ≥ mean control +0.30 |
| H7 augmented over control all | mean augmented DAgger over 18 combos ≥ mean control +0.30 |
| H8 augmented BC weak | mean augmented BC over 18 combos ≤0.40 |
| H9 replay/hash | exact (default/range60 seed 850150) |
| H10 cost | rows/episodes/geometries/ranges/combos/seconds reported |

## Freeze rule

- All gates pass: combined geometry+range coverage closes both mismatches;
  report positive; no benchmark freeze.
- Any gate fails: report mixed/negative honestly; do not lower gates or retune
  geometry variants, sensor ranges, episodes, features, thresholds, or seeds.
- H1/H2/H4 fail: task/baseline invalid; report.
- H3/H5/H6/H7/H8 fail: report with exact combo failures.
- H9/H10 fail: determinism/reporting issue; fix before interpreting.
- Do not retune 0207–0215 or 0231–0246.

## Do not

- Change canonical state/physics/collision/replay or frozen `drone-v0.1`.
- Add hidden state, new features, or new mechanics.
- Freeze a benchmark or mix drone/factory scores.
