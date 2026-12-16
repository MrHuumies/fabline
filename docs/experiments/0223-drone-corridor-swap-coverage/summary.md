# Experiment 0223 — Geometry-coverage DAgger for the corridor local policy

- **Status:** complete (**mixed**: H6 held-out transfer fails; 9 of 10 gates
  pass; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-16
- **Type:** world #2 / corridor geometry-coverage curriculum DAgger
- **Task:** `world.drone.corridor-swap.v1`
- **Code:** `src/fabline/harness/drone_corridor_swap_coverage.py`
- **CLI:** `python -m fabline drone-corridor-swap-coverage`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0050, ADR 0067, ADR 0104, ADR 0105, ADR 0106, ADR 0107,
  experiments 0209/0210, 0220–0222

## Result in one paragraph

**Geometry-coverage DAgger fixes the 0222 boundary-lane completion weakness on
all six training variants (and two lane-shift held-outs), but fails transfer to
the held-out compact-x geometry.** On fresh seeds 310150–310169, coverage
DAgger reaches **1.00 task/world success / 0 collisions** on every training
variant; `edge_lane_high` rises from control **0.60** to **1.00**, and mean edge
success rises from **0.80** to **1.00** (+0.20). It also reaches 1.00 on
`heldout_lane_low` and `heldout_lane_high`, with zero collisions everywhere
(min sep ≥6.51). However, on **`heldout_compact_x`** coverage DAgger falls to
**0.30 success** vs control **0.90**, so the pre-registered **H6 held-out
transfer gate fails**. Nine of ten gates pass; coverage BC averages 0.3056;
the result is mixed and is not retuned or re-run on formal seeds.

## Pilot (disclosed)

Pilot eval seeds `300150–300169`; training exactly as formal (control: 20
teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000, default geometry
only, rows 34,316 → 189,592; coverage: 48 teacher + 2 × 48 DAgger episodes
cyclically across the six 0222 training variants, rows 82,872 → 387,404; same
17-feature local view, sensor range 60, hidden 64×64 MLP max_iter 300, teacher
settle radius 7, canonical collision radius 1). Pilot time 745.2 s.

| Variant | Split | Control DAgger | Coverage BC | Coverage DAgger | Coverage coll | Coverage min sep |
|---|---|---:|---:|---:|---:|---:|
| default | train | 1.00 | 0.45 | 1.00 | 0.00 | 6.23 |
| narrow_lane | train | 1.00 | 0.45 | 1.00 | 0.00 | 6.23 |
| edge_lane_low | train | 1.00 | 0.20 | 1.00 | 0.00 | 6.31 |
| edge_lane_high | train | 0.85 | 0.00 | 0.95 | 0.00 | 6.46 |
| wide_x | train | 1.00 | 0.35 | 1.00 | 0.00 | 5.30 |
| far_start | train | 1.00 | 0.25 | 1.00 | 0.00 | 5.21 |
| heldout_lane_low | heldout | 1.00 | 0.50 | 1.00 | 0.00 | 6.27 |
| heldout_lane_high | heldout | 0.95 | 0.30 | 1.00 | 0.00 | 6.20 |
| heldout_compact_x | heldout | 0.85 | 0.00 | **0.40** | 0.00 | 6.05 |

Pilot coverage edge mean was 0.975 vs control 0.925 (+0.050; H5 failed at
+0.10), and held-out transfer failed on `heldout_compact_x`. The formal
experiment kept the pilot design and gates unchanged and disclosed these
failures before inspecting formal seeds 310150–310169.

## Method

- Task contract `world.drone.corridor-swap.v1`: four drones swap left/right
  pairs across one seeded corridor lane; canonical collision radius 1.0; task
  success = world success (all four alive and at targets); max 1,500 steps;
  teacher settle radius 7.0.
- Six fixed training variants from 0222: `default`, `narrow_lane`,
  `edge_lane_low`, `edge_lane_high`, `wide_x`, `far_start`.
- Three fixed held-out variants not trained on: `heldout_lane_low` (lane y
  24–36, default x ranges), `heldout_lane_high` (lane y 64–76, default x
  ranges), `heldout_compact_x` (default lane, x ranges 12–20 / 28–36 / 64–72 /
  80–88).
- Control policy: default geometry only; 20 teacher episodes seeds 31000–31019
  + 2 × 20 DAgger episodes seeds 32000–32019 / 33000–33019.
- Coverage policy: 48 teacher episodes + 2 × 48 DAgger episodes cycling
  through all six training variants, seeds 31000 / 32000 / 33000; same
  17-feature per-drone local observation, sensor range 60, shared 64×64 MLP
  (StandardScaler, max_iter 300, random_state 0).
- Evaluation per training and held-out variant: independent PD, settle-7
  teacher, control DAgger, coverage BC, coverage DAgger on fresh seeds
  310150–310169.
- Replay: coverage DAgger on default variant seed 310150; exact state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 310150–310169)

| Variant | Split | Control DAgger | Coverage BC | Coverage DAgger | Coverage coll | Coverage min sep | Coverage steps |
|---|---|---:|---:|---:|---:|---:|---:|
| default | train | 1.00 | 0.45 | **1.00** | 0.00 | 7.24 | 442.6 |
| narrow_lane | train | 1.00 | 0.45 | **1.00** | 0.00 | 7.27 | 442.5 |
| edge_lane_low | train | 1.00 | 0.40 | **1.00** | 0.00 | 7.62 | 441.3 |
| edge_lane_high | train | 0.60 | 0.15 | **1.00** | 0.00 | 7.89 | 442.8 |
| wide_x | train | 0.95 | 0.40 | **1.00** | 0.00 | 6.51 | 439.6 |
| far_start | train | 0.95 | 0.10 | **1.00** | 0.00 | 6.58 | 442.1 |
| heldout_lane_low | heldout | 1.00 | 0.55 | **1.00** | 0.00 | 7.45 | 442.0 |
| heldout_lane_high | heldout | 1.00 | 0.25 | **1.00** | 0.00 | 7.06 | 443.8 |
| heldout_compact_x | heldout | 0.90 | 0.00 | **0.30** | 0.00 | 7.41 | 1194.3 |

- Independent PD: 0.00 task/world success, collisions 1.00 on every variant
  (min sep 0.000–0.014).
- Teacher: 1.00 task/world success, 0 collisions on every variant (min sep
  6.58–8.25; score 10.3663–10.4923).
- Control DAgger: edge_lane_high 0.60 (min sep 2.49, final distance 6.31),
  wide_x/far_start 0.95, heldout_compact_x 0.90 (min sep 1.03, final distance
  3.11), other variants 1.00.
- Coverage DAgger: 1.00 on all six training variants and both lane held-outs;
  `heldout_compact_x` only 0.30 (score 3.3433, final distance 3.82, 1194.3
  steps) despite zero collisions and min sep 7.41.
- Coverage BC: mean success 0.3056 across the nine variants (range 0.00–0.55;
  collisions 0.35–0.90).
- Summary: coverage mean success 0.9222 vs BC 0.3056; coverage edge mean 1.00
  vs control edge 0.80 (+0.20). Rows: control 34,316/189,592; coverage
  82,872/387,404; 6 training + 3 held-out variants × 20 seeds; training/eval
  744.4 s. Replay exact: default seed 310150, 443 actions, hash
  `64ba045d296d1803fc921742cd322182dd238b1b3594aeace2d83bfb78f4a7e1`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every training+heldout variant success ≥0.80, collisions ≤0.05, min sep ≥4 | **pass**, 1.00 / 0.00 / 6.58 min |
| H2 independent fails all | every variant success ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 boundary recovered | edge_lane_low/high coverage success ≥0.80, collisions ≤0.05 | **pass**, 1.00 / 1.00 / 0.00 |
| H4 interior preserved | default/narrow/wide/far coverage success ≥0.80, collisions ≤0.05 | **pass**, all 1.00 / 0.00 |
| H5 coverage improves edge | coverage edge mean ≥ control edge mean +0.10 | **pass**, 1.00 vs 0.80 (+0.20) |
| H6 held-out transfer | every held-out variant coverage success ≥0.80, collisions ≤0.05 | **fail**, compact_x 0.30; lane held-outs 1.00 |
| H7 safety preserved | every variant coverage collisions ≤0.05, min sep ≥4 | **pass**, 0.00 / 6.51 min |
| H8 coverage over BC | mean coverage ≥ mean BC +0.40 | **pass**, 0.9222 vs 0.3056 (+0.6167) |
| H9 replay/hash | exact | **pass** |
| H10 cost | rows/episodes/variants/seconds reported | **pass** |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Coverage training closes the boundary completion gap on the training
  distribution.** `edge_lane_high` recovers from 0.60 to 1.00 and all six
  training variants reach 1.00 with zero collisions; teacher and independent
  controls behave as expected.
- **Lane-coordinate shifts transfer.** Both unseen lane bands
  (`heldout_lane_low`, `heldout_lane_high`) reach 1.00, with teacher-level
  scores and steps.
- **Held-out x-shape transfer fails.** Coverage DAgger drops to 0.30 on
  `heldout_compact_x` (control 0.90). Training only on the six 0222 variants
  does not generalize to a compressed x-corridor shape; the policy avoids
  collisions (0 collisions, min sep 7.41) but fails to complete the swap.
- **BC remains weak and unsafe.** Coverage BC mean success is 0.3056 with
  collisions 0.35–0.90; DAgger is still required.
- **Safety transfers even when completion does not.** Every coverage variant
  has zero collisions and min separation ≥6.51.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Do not retune 0223, add `compact_x` to training, or change held-out gates on
   these formal seeds; report mixed transfer result as-is.
2. If pursuing geometry interpolation, pre-register a new experiment with
   explicitly held-out shape families or a shape-parameterized training
   curriculum on fresh seeds.
3. Future benchmark version (`drone-v0.2`) only if the corridor task is
   promoted; do not modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-corridor-swap.md`](../../tasks/drone-corridor-swap.md)
- ADR: [`../../decisions/0107-drone-corridor-swap-coverage.md`](../../decisions/0107-drone-corridor-swap-coverage.md)
- RFC: [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md)
- Raw results: `results/drone-corridor-swap-coverage/` (ignored)
