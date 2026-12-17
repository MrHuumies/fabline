# Experiment 0227 — Travel-span coverage DAgger for formation-convoy policy

- **Status:** preregistered
- **Date:** 2026-12-17
- **Type:** world #2 / learned formation-convoy travel-span coverage DAgger
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy_coverage.py`
- **CLI:** `python -m fabline drone-formation-convoy-coverage`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0108–0111,
  experiments 0223–0226

## Question

Can coverage DAgger trained across multiple corridor travel spans recover the
0226 `wide_travel` / `far_travel` formation-constraint failures while preserving
default behavior and canonical collision safety? Does the travel-span coverage
policy transfer to held-out travel shapes (interpolated span, shifted offset,
and farther extrapolation)?

## Pilot (disclosed)

Pilot eval seeds `390150–390169`; formal seeds `400150–400169` were not
inspected before this pre-registration. Task geometry/constraints/teacher
unchanged from 0224/0226: lane y 40–60, formation radius 7–9, corridor band
±20, formation-radius max 11, canonical collision radius 1.

Training variants (4 travel spans): `default` centers 24/76, `short_travel`
30/70, `wide_travel` 18/82, `far_travel` 14/86. Held-out variants (3):
`heldout_span58` centers 21/79, `heldout_offset64` centers 20/84,
`heldout_very_far` centers 10/90.

Control policy: default geometry only, 20 teacher + 2 × 20 DAgger episodes
seeds 31000/32000/33000 (rows 37,492 → 193,788). Coverage policy: 48 teacher +
2 × 48 DAgger episodes cycling across the four training travel variants, same
17-feature local view, sensor range 60, shared 64×64 MLP max_iter 300
(rows 90,224 → 470,028). Pilot 708.1 s.

| Variant | Split | Control DAgger | Coverage BC | Coverage DAgger | Coll | Viol | Min sep | Steps |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| default | train | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.38 | 475.7 |
| short_travel | train | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.07 | 470.2 |
| wide_travel | train | 0.40 | 0.00 | **1.00** | 0.00 | 0.00 | 9.53 | 478.6 |
| far_travel | train | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.03 | 481.9 |
| heldout_span58 | heldout | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.40 | 477.5 |
| heldout_offset64 | heldout | 0.15 | 0.00 | **1.00** | 0.00 | 0.00 | 8.35 | 484.5 |
| heldout_very_far | heldout | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 7.82 | 488.8 |

Pilot summary: coverage mean 1.00 vs coverage BC 0.00; coverage travel mean
1.00 vs control travel mean 0.467 (+0.533). Teacher 1.00 / 0 collisions / 0
violations all variants; independent 0.00 / collisions 1.00 all variants.
Pilot replay coverage DAgger default seed 390150: 471 actions, exact. All 10
gates pass on pilot; formal design/gates are unchanged and formal seeds are
fresh.

## Method

- Task contract `world.drone.formation-convoy.v1` unchanged from 0224;
  formation radius ≤11.0 and corridor band ±20 every tick including reset;
  canonical collision radius 1.0; task success = world success and no violation.
- Control policy: default geometry only; 20 teacher episodes seeds 31000–31019
  + 2 × 20 DAgger episodes seeds 32000–32019 / 33000–33019.
- Coverage policy: 48 teacher episodes + 2 × 48 DAgger episodes cycling
  through the four training travel variants, seeds 31000 / 32000 / 33000;
  same 17-feature local view, sensor range 60, shared 64×64 MLP
  (StandardScaler, max_iter 300, random_state 0).
- Evaluate independent PD, teacher, control DAgger, coverage BC, and coverage
  DAgger on every training and held-out variant over fresh evaluation seeds
  `400150–400169`.
- Replay: coverage DAgger on default variant seed 400150; exact state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every training+heldout variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails all | every variant task success ≤0.20, collisions ≥0.80 |
| H3 default preserved | default coverage DAgger task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H4 seen travel recovered | short/wide/far coverage DAgger task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H5 held-out transfer | every held-out variant coverage DAgger task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H6 collision safety | every variant coverage DAgger collisions ≤0.05, min sep ≥4 |
| H7 coverage improves travel | mean short/wide/far coverage DAgger ≥ mean control DAgger +0.30 |
| H8 coverage over BC | mean coverage DAgger ≥ mean coverage BC +0.40 across all variants |
| H9 replay/hash | exact (coverage DAgger default seed 400150) |
| H10 cost | rows/episodes/variants/seconds reported |

## Freeze rule

- All gates pass: travel-span coverage recovers seen travel spans and transfers
  to held-out travel shapes; no benchmark freeze.
- H1/H2 fail: task/baseline invalid on variant; stop/report.
- H3–H8 fail: recovery/transfer claim differs; report grid honestly without
  test tuning.
- H9/H10 fail: determinism/reporting issue; fix before interpreting.
- Do not tune variants, held-out definitions, task limits, teacher settle/phase
  parameters, features, model/DAgger budgets, or formal seeds on test; do not
  retune 0225/0226.

## Do not

- Add held-out definitions or change gates after pilot.
- Change canonical collision/world defaults or frozen `drone-v0.1`.
- Freeze a benchmark or mix drone/factory scores.
