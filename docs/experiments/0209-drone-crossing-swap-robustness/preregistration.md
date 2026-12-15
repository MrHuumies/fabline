# Experiment 0209 — Geometry-shift robustness of the learned separation policy

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / learned separation policy geometry-shift robustness
- **Task:** `world.drone.crossing-swap.v1`
- **Code:** `src/fabline/harness/drone_crossing_swap_robustness.py`
- **CLI:** `python -m fabline drone-crossing-swap-robustness`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0049, ADR 0067, ADR 0085, ADR 0086, ADR 0087,
  experiments 0207–0208

## Question

Does the centralized DAgger separation policy trained in 0208 generalize
across lane/start-range shifts (narrow lane, wider or farther crossing) while
keeping separation safe? Where does it degrade — interior shifts or boundary
lanes? Does the scripted teacher remain valid on every shift?

## Pilot (disclosed)

Fresh eval seeds 130150–130169; training exactly as 0208 default geometry
(20 teacher + 2 × 20 DAgger episodes seeds 31000 / 32000 / 33000 blocks);
`separation_min=8.0`. Geometry shifts:
`default` (lane 20–80, x 10–25/75–90), `narrow_lane` (42–58),
`edge_lane_low` (8–22), `edge_lane_high` (78–92), `wide_x` (x 5–20/80–95),
`far_start` (x 5–12/88–95).

| Variant | Teacher task | Teacher viol | Dagger task | Dagger viol | Dagger min sep | BC task |
|---|---:|---:|---:|---:|---:|---:|
| default | 1.00 | 0.00 | 0.90 | 0.00 | 10.03 | 0.05 |
| narrow_lane | 1.00 | 0.00 | 0.90 | 0.00 | 10.22 | 0.30 |
| edge_lane_low | 1.00 | 0.00 | 0.55 | 0.00 | 10.28 | 0.00 |
| edge_lane_high | 1.00 | 0.00 | 0.40 | 0.00 | 9.15 | 0.10 |
| wide_x | 1.00 | 0.00 | 0.90 | 0.00 | 8.64 | 0.05 |
| far_start | 1.00 | 0.00 | 0.90 | 0.00 | 8.28 | 0.10 |

Independent PD fails task success (0.00) with violations 1.00 on every
variant; teacher min separation is 9.07–10.26 across variants. Pilot suggests
interior shifts generalize, edge lanes degrade completion while preserving
safety.

## Method

- Task contract: `world.drone.crossing-swap.v1` per RFC 0049; task-layer
  separation_min=8.0; task success = world success and no violation.
- Train a fresh central BC/DAgger policy on the default geometry exactly as
  0208: `world.observe()` 20 features → 4D action; `StandardScaler` +
  `MLPRegressor(hidden=(64, 64), max_iter=300, random_state=0)`; 20 teacher
  episodes seeds 31000–31019; 2 DAgger rounds × 20 episodes seeds 32000–32019
  and 33000–33019.
- Six geometry variants fixed above; evaluate independent PD, teacher, BC, and
  final DAgger on 20 fresh eval seeds 130150–130169 per variant.
- Report task success, world success, violations, min minimum separation,
  steps, score.
- Replay: final DAgger on default variant seed 130150; replay hash exact.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every variant teacher success ≥0.80 and violations ≤0.05 |
| H2 independent fails all | every variant independent success ≤0.20 and violations ≥0.80 |
| H3 default learned | default DAgger success ≥0.80, violations ≤0.05, min sep ≥8 |
| H4 moderate shifts generalize | narrow_lane/wide_x/far_start DAgger success ≥0.80 and violations ≤0.05 |
| H5 edge shifts degrade | edge_lane_low/high DAgger success ≤0.70 and violations ≤0.05 |
| H6 safety preserved | every variant DAgger violations ≤0.05 and min min sep ≥8 |
| H7 DAgger over BC | mean DAgger task success across variants ≥ mean BC +0.40 |
| H8 replay/hash | exact |
| H9 cost | rows/seconds/episodes/variants reported |

## Freeze rule

- All gates pass: geometry robustness boundary mapped (interior generalizes,
  edge lanes degrade); no benchmark freeze.
- H1 fail: scripted teacher is not valid on a variant; do not interpret
  learned failure on that variant.
- H3–H5 fail: robustness claim differs; report the grid as observed, no
  tuning on test.
- H6 fail: learned policy loses separation safety; report negative/mixed.
- H7–H9 fail: baseline/reporting issue; fix before interpreting.
- Do not tune geometry ranges, separation_min, teacher gains, observation
  features, model/DAgger budgets, eval seeds, or task on test.

## Do not

- Add canonical collision physics or new task mechanics here.
- Tune the policy or geometry grid on test.
- Freeze a benchmark.
- Mix drone and factory scores.
