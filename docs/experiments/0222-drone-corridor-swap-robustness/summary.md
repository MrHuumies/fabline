# Experiment 0222 — Geometry-shift robustness of the corridor local policy

- **Status:** complete (**mixed**: H5 boundary-degradation gate fails; 8 of 9
  gates pass; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-16
- **Type:** world #2 / learned corridor-swap local-policy geometry robustness
- **Task:** `world.drone.corridor-swap.v1`
- **Code:** `src/fabline/harness/drone_corridor_swap_robustness.py`
- **CLI:** `python -m fabline drone-corridor-swap-robustness`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0050, ADR 0067, ADR 0104, ADR 0105, ADR 0106,
  experiments 0209/0212/0214, 0220–0221

## Result in one paragraph

**The 0221 corridor local DAgger policy transfers to interior geometry shifts
and remains collision-safe on all six variants, but the pre-registered
boundary-degradation claim is not confirmed (H5 fails).** On fresh seeds
290150–290169, the settle-7 teacher and local DAgger reach 1.00 success on
`default`, `narrow_lane`, `wide_x`, and `far_start`; `edge_lane_low` is 1.00
and `edge_lane_high` drops to **0.85** (0 collisions, min sep 6.79, mean steps
625.7). Mean edge success is **0.925** vs interior **1.00** (gap 0.075),
missing the pre-registered `mean edge ≤ 0.90` and `interior ≥ edge + 0.10`
thresholds. All variants keep zero DAgger collisions and min separation
≥4.57 (H6 passes). Local BC stays near zero (mean 0.0083). Eight of nine gates
pass; the result is mixed and is not retuned or re-run on formal seeds.

## Pilot (disclosed)

Pilot eval seeds 280150–280169; training exactly as 0221 default geometry
(20 teacher + 2 × 20 DAgger episodes seeds 31000 / 32000 / 33000 blocks;
17-feature local view, sensor range 60, hidden 64×64 max_iter 300, teacher
settle radius 7, canonical collision radius 1; 123.9 s, rows 34,316 → 154,316
→ 189,592). Geometry variants: `default` (lane y 40–60, x
8–16/24–32/68–76/84–92), `narrow_lane` (lane 45–55), `edge_lane_low`
(8–22), `edge_lane_high` (78–92), `wide_x` (x 4–12/22–30/70–78/88–96),
`far_start` (x 2–8/22–28/72–78/92–98).

| Variant | Teacher | Local BC | Local DAgger | DAgger coll | DAgger min sep |
|---|---:|---:|---:|---:|---:|
| default | 1.00 | 0.00 | 1.00 | 0.00 | 7.43 |
| narrow_lane | 1.00 | 0.00 | 1.00 | 0.00 | 7.53 |
| edge_lane_low | 1.00 | 0.00 | 0.95 | 0.00 | 7.54 |
| edge_lane_high | 1.00 | 0.00 | 0.70 | 0.00 | 6.97 |
| wide_x | 1.00 | 0.00 | 1.00 | 0.00 | 7.02 |
| far_start | 1.00 | 0.00 | 1.00 | 0.00 | 6.71 |

Independent PD failed all variants (0.00 success, collisions 1.00); teacher
was 1.00 on all variants with zero collisions and min sep 6.45–7.58. The pilot
suggested interior generalization and boundary degradation; formal seeds show
the boundary drop is smaller and concentrated on the high edge lane.

## Method

- Task contract `world.drone.corridor-swap.v1`: four drones swap left/right
  pairs across one seeded corridor lane; canonical collision radius 1.0; task
  success = world success (all four alive and at targets); max 1,500 steps.
- Train one shared local BC/DAgger policy on default geometry exactly as 0221:
  17-feature per-drone local view, sensor range 60, shared 64×64 MLP
  (StandardScaler, max_iter 300, random_state 0), 20 teacher + 2 × 20 DAgger
  episodes seeds 31000/32000/33000, teacher settle radius 7.
- Six pre-registered variants evaluated with independent PD, settle-7 teacher,
  local BC, and final local DAgger on fresh seeds 290150–290169.
- Replay final local DAgger on default variant seed 290150; exact state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 290150–290169)

DAgger, collision rate, and min separation by variant:

| Variant | Teacher | Local BC | Local DAgger | DAgger coll | DAgger min sep | DAgger steps |
|---|---:|---:|---:|---:|---:|---:|
| default | 1.00 | 0.05 | **1.00** | 0.00 | 7.23 | 435.4 |
| narrow_lane | 1.00 | 0.00 | **1.00** | 0.00 | 7.24 | 435.3 |
| edge_lane_low | 1.00 | 0.00 | **1.00** | 0.00 | 4.57 | 432.4 |
| edge_lane_high | 1.00 | 0.00 | **0.85** | 0.00 | 6.79 | 625.7 |
| wide_x | 1.00 | 0.00 | **1.00** | 0.00 | 6.77 | 444.1 |
| far_start | 1.00 | 0.00 | **1.00** | 0.00 | 7.36 | 449.8 |

- Independent PD: 0.00 success / 1.00 collisions on every variant (min sep
  0.008); teacher: 1.00 / 0 collisions on every variant (min sep 5.70–7.68);
  local BC: mean 0.0083 success (default 0.05, others 0.00; collisions
  0.95–1.00).
- Local DAgger: mean success 0.975 (interior 1.00, edge 0.925); every variant
  0.00 collisions and min sep ≥4.57; edge_lane_high score 8.9031, mean final
  distance 2.88, mean steps 625.7; other variants score 10.4186–10.4895.
- Rows: teacher 34,316; final DAgger 189,592; 6 variants × 20 seeds.
  Training/eval 364.9 s.
- Replay exact: default variant seed 290150, 472 actions, hash
  `bb54d97e7be0e5911640ee2a1fb12947302e5ee5fdda619e4a6205cb3f4cca74`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every variant success ≥0.80, collisions ≤0.05, min sep ≥4 | **pass**, 1.00 / 0.00 / 5.70 min |
| H2 independent fails all | every variant success ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 local BC weak | mean BC success ≤0.20 | **pass**, 0.0083 |
| H4 interior generalizes | default/narrow/wide/far success ≥0.80, collisions ≤0.05 | **pass**, all 1.00 / 0.00 |
| H5 boundary degrades | mean edge ≤0.90 and interior ≥ edge +0.10 | **fail**, edge 0.925, gap 0.075 |
| H6 safety preserved | every variant DAgger collisions ≤0.05, min sep ≥4 | **pass**, 0.00 / 4.57 min |
| H7 DAgger over BC | mean DAgger ≥ mean BC +0.40 | **pass**, +0.967 |
| H8 replay/hash | exact | **pass** |
| H9 cost | rows/seconds/episodes/variants reported | **pass** |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Interior geometry shifts generalize cleanly.** `narrow_lane`, `wide_x`,
  and `far_start` all stay at 1.00 success with zero collisions and near-teacher
  scores.
- **Boundary-lane degradation is only partially confirmed.** The high edge
  lane drops to 0.85 (3/20 failures, longer steps, final distance 2.88), but
  the low edge lane is 1.00 on formal seeds, so the pre-registered mean-edge
  ≤0.90 / ≥0.10-gap claim fails. Do not rewrite the gate or tune on formal
  seeds.
- **Collision safety transfers despite completion loss.** All six variants
  keep zero collisions and min separation ≥4.57, though `edge_lane_low` has
  the thinnest margin (4.57 vs the 4.0 gate).
- **BC remains unsafe.** Local BC succeeds at 0.0083 mean and collides in
  0.95–1.00 of episodes.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report the mixed boundary result; do not retune geometry, training, or
   formal seeds.
2. If boundary robustness is pursued later, pre-register a new experiment
   (e.g., boundary-aware training or a collision-radius sweep) on fresh seeds.
3. Future benchmark version (`drone-v0.2`) only if the corridor task is
   promoted; do not modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-corridor-swap.md`](../../tasks/drone-corridor-swap.md)
- ADR: [`../../decisions/0106-drone-corridor-swap-robustness.md`](../../decisions/0106-drone-corridor-swap-robustness.md)
- RFC: [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md)
- Raw results: `results/drone-corridor-swap-robustness/` (ignored)
