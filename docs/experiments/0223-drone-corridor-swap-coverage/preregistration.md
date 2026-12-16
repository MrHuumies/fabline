# Experiment 0223 — Geometry-coverage DAgger for the corridor local policy

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / corridor geometry-coverage curriculum DAgger
- **Task:** `world.drone.corridor-swap.v1`
- **Code:** `src/fabline/harness/drone_corridor_swap_coverage.py`
- **CLI:** `python -m fabline drone-corridor-swap-coverage`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0050, ADR 0067, ADR 0104, ADR 0105, ADR 0106, ADR 0107,
  experiments 0209/0210, 0220–0222

## Question

Does training shared local-view DAgger across the six corridor geometry
variants (including boundary lanes) recover 0222's `edge_lane_high` completion
weakness while preserving interior generalization and canonical collision
safety? More importantly, does coverage training transfer to **held-out**
corridor geometry shifts not seen during training, rather than only fitting the
training variants?

## Pilot (disclosed)

Pilot eval seeds `300150–300169` (validation block, not the formal seeds).
Control policy: 0221/0222 protocol on default geometry only — 20 teacher +
2 × 20 DAgger episodes seeds 31000 / 32000 / 33000 blocks; 34,316 teacher /
189,592 final DAgger rows. Coverage policy: 48 teacher + 2 × 48 DAgger
episodes distributed cyclically across the six 0222 training variants
(`default`, `narrow_lane`, `edge_lane_low`, `edge_lane_high`, `wide_x`,
`far_start`), same 17-feature local observation, sensor range 60, teacher
settle radius 7, shared 64×64 MLP max_iter 300, canonical collision radius 1;
82,872 teacher / 387,404 final DAgger rows. Held-out variants not trained on:

- `heldout_lane_low`: lane y 24–36 (default x ranges);
- `heldout_lane_high`: lane y 64–76 (default x ranges);
- `heldout_compact_x`: default lane, x ranges 12–20 / 28–36 / 64–72 / 80–88.

Pilot time 745.2 s; 6 training + 3 held-out variants × 20 seeds. Replay
coverage DAgger default seed 300150: 435 actions, exact.

| Variant | Split | Control DAgger | Coverage BC | Coverage DAgger | Coverage collisions | Coverage min sep | Coverage steps |
|---|---|---:|---:|---:|---:|---:|---:|
| default | train | 1.00 | 0.45 | 1.00 | 0.00 | 6.23 | 443.2 |
| narrow_lane | train | 1.00 | 0.45 | 1.00 | 0.00 | 6.23 | 443.1 |
| edge_lane_low | train | 1.00 | 0.20 | 1.00 | 0.00 | 6.31 | 444.9 |
| edge_lane_high | train | 0.85 | 0.00 | 0.95 | 0.00 | 6.46 | 496.8 |
| wide_x | train | 1.00 | 0.35 | 1.00 | 0.00 | 5.30 | 438.6 |
| far_start | train | 1.00 | 0.25 | 1.00 | 0.00 | 5.21 | 442.1 |
| heldout_lane_low | heldout | 1.00 | 0.50 | 1.00 | 0.00 | 6.27 | 443.3 |
| heldout_lane_high | heldout | 0.95 | 0.30 | 1.00 | 0.00 | 6.20 | 445.7 |
| heldout_compact_x | heldout | 0.85 | 0.00 | **0.40** | 0.00 | 6.05 | 1106.7 |

Pilot teacher is 1.00 / 0 collisions on all variants (min sep 5.56–7.73);
independent PD is 0.00 / collisions 1.00 on all variants. Pilot coverage edge
mean is 0.975 vs control 0.925 (+0.050), so the pre-registered +0.10 edge
improvement gate fails; held-out transfer also fails because
`heldout_compact_x` is 0.40. Coverage safety holds everywhere (0 collisions,
min sep ≥5.21). The formal experiment keeps the pilot design and gates
unchanged and reports the mixed result honestly on fresh formal seeds
`310150–310169` (not inspected before this pre-registration).

## Method

- Task contract `world.drone.corridor-swap.v1`: four drones swap left/right
  pairs across one seeded corridor lane; canonical collision radius 1.0; task
  success = world success (all four alive and at targets); max 1,500 steps;
  teacher settle radius 7.0.
- Six fixed training variants from 0222; three fixed held-out variants above.
- Control policy: default geometry only; 20 teacher episodes seeds 31000–31019
  + 2 × 20 DAgger episodes seeds 32000–32019 / 33000–33019.
- Coverage policy: 48 teacher episodes + 2 × 48 DAgger episodes cycling
  through all six training variants, seeds 31000 / 32000 / 33000; same
  17-feature per-drone local observation, sensor range 60, shared 64×64 MLP
  (StandardScaler, max_iter 300, random_state 0).
- Evaluate independent PD, settle-7 teacher, control DAgger, coverage BC, and
  coverage DAgger on every training and held-out variant over fresh eval seeds
  `310150–310169`.
- Replay: coverage DAgger on default variant seed 310150; exact state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every training+heldout variant success ≥0.80, collisions ≤0.05, min sep ≥4 |
| H2 independent fails all | every variant success ≤0.20, collisions ≥0.80 |
| H3 boundary recovered | edge_lane_low/high coverage DAgger success ≥0.80, collisions ≤0.05 |
| H4 interior preserved | default/narrow/wide/far coverage DAgger success ≥0.80, collisions ≤0.05 |
| H5 coverage improves edge | mean edge coverage DAgger ≥ mean edge control DAgger +0.10 |
| H6 held-out transfer | every held-out variant coverage DAgger success ≥0.80, collisions ≤0.05 |
| H7 safety preserved | every variant coverage DAgger collisions ≤0.05, min sep ≥4 |
| H8 coverage over BC | mean coverage DAgger ≥ mean coverage BC +0.40 |
| H9 replay/hash | exact |
| H10 cost | rows/episodes/variants/seconds reported |

## Freeze rule

- All gates pass: geometry-coverage curriculum recovers boundary lanes and
  transfers to held-out geometry; no benchmark freeze.
- H1–H2 fail: task/baseline invalid; stop.
- H3–H6 fail: recovery/transfer claim differs; report honestly without test
  tuning.
- H7 fail: safety regression; report negative/mixed.
- H8–H10 fail: baseline/reporting issue; fix before interpreting.
- Do not tune variants, held-out definitions, teacher settle radius, sensor
  range, features, model/DAgger budgets, or formal seeds on test.

## Do not

- Change canonical collision behavior, world defaults, frozen `drone-v0.1`, or
  factory assets.
- Tune on formal seeds or freeze a benchmark.
- Mix drone and factory scores.
