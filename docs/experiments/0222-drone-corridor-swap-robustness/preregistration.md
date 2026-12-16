# Experiment 0222 — Geometry-shift robustness of the corridor local policy

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / learned corridor-swap local-policy geometry robustness
- **Task:** `world.drone.corridor-swap.v1`
- **Code:** `src/fabline/harness/drone_corridor_swap_robustness.py`
- **CLI:** `python -m fabline drone-corridor-swap-robustness`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0050, ADR 0067, ADR 0104, ADR 0105, ADR 0106,
  experiments 0209/0212/0214, 0220–0221

## Question

Does the shared local-view BC/DAgger corridor policy trained only on the
default corridor geometry generalize across corridor lane/start/target shifts?
Where does it degrade — interior shifts or boundary lanes? Does it preserve
canonical collision safety (zero collisions, min separation ≥4) on every
variant? Does the scripted settle-7 teacher remain valid on every shift?

## Pilot (disclosed)

Pilot eval seeds 280150–280169; training exactly as 0221 default geometry
(20 teacher + 2 × 20 DAgger episodes seeds 31000 / 32000 / 33000 blocks;
hidden64, max_iter300, sensor range60, teacher settle radius7, canonical
collision radius1; 123.9 s, rows 34,316 → 189,592). Geometry variants:
`default` (lane 40–60, x 8–16/24–32/68–76/84–92), `narrow_lane` (45–55),
`edge_lane_low` (8–22), `edge_lane_high` (78–92), `wide_x` (x
4–12/22–30/70–78/88–96), `far_start` (x 2–8/22–28/72–78/92–98).

| Variant | Teacher | Local BC | Local DAgger | DAgger coll | DAgger min sep |
|---|---:|---:|---:|---:|---:|
| default | 1.00 | 0.00 | 1.00 | 0.00 | 7.43 |
| narrow_lane | 1.00 | 0.00 | 1.00 | 0.00 | 7.53 |
| edge_lane_low | 1.00 | 0.00 | 0.95 | 0.00 | 7.54 |
| edge_lane_high | 1.00 | 0.00 | 0.70 | 0.00 | 6.97 |
| wide_x | 1.00 | 0.00 | 1.00 | 0.00 | 7.02 |
| far_start | 1.00 | 0.00 | 1.00 | 0.00 | 6.71 |

Independent PD fails all variants (0.00 task success, collisions 1.00).
Teacher is 1.00 on all variants with zero collisions and min sep 6.45–7.58.
Pilot suggests interior shifts generalize, boundary lanes degrade completion
while preserving safety, and BC fails.

## Method

- Task contract: `world.drone.corridor-swap.v1`; canonical collision radius
  1.0; task success = world success (all four alive and at targets).
- Train one shared local BC/DAgger policy on default geometry exactly as 0221:
  17-feature per-drone local view, sensor range60, hidden64 MLP max_iter300,
  20 teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000, teacher
  settle_radius=7.
- Six variants fixed above; evaluate independent PD, settle-7 teacher, local
  BC, and final local DAgger on fresh eval seeds 290150–290169 (not inspected
  before this pre-registration) per variant.
- Report task/world success, collision rate, min min separation, steps,
  score.
- Replay: final local DAgger on default variant seed 290150; hash exact.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every variant success ≥0.80, collisions ≤0.05, min sep ≥4 |
| H2 independent fails all | every variant success ≤0.20, collisions ≥0.80 |
| H3 local BC weak | mean local BC success ≤0.20 |
| H4 interior generalizes | default/narrow/wide/far DAgger success ≥0.80, collisions ≤0.05 |
| H5 boundary degrades | mean edge DAgger success ≤0.90 and interior ≥ edge +0.10 |
| H6 safety preserved | every variant DAgger collisions ≤0.05 and min sep ≥4 |
| H7 DAgger over BC | mean DAgger success ≥ mean BC +0.40 |
| H8 replay/hash | exact |
| H9 cost | rows/seconds/episodes/variants reported |

## Freeze rule

- All gates pass: corridor geometry robustness boundary mapped; no benchmark
  freeze.
- H1 fail: teacher invalid on variant; do not interpret learned failure.
- H2 fail: independent collision not discriminating; report.
- H3–H7 fail: robustness claim differs; report grid honestly, no tuning on
  formal seeds.
- H8/H9 fail: determinism/reporting issue; fix before interpreting.
- Do not tune geometry ranges, teacher settle radius, sensor range, features,
  model/DAgger budgets, eval seeds, or task on test.

## Do not

- Add canonical collision or frozen benchmark changes.
- Tune on formal seeds or freeze a benchmark.
- Mix drone and factory scores.
