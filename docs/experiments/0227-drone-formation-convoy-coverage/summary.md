# Experiment 0227 — Travel-span coverage DAgger for formation-convoy policy

- **Status:** complete (positive travel-span coverage recovery + held-out
  transfer; all 10 gates pass; no benchmark freeze; frozen `drone-v0.1`
  untouched)
- **Date:** 2026-12-17
- **Type:** world #2 / learned formation-convoy travel-span coverage DAgger
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy_coverage.py`
- **CLI:** `python -m fabline drone-formation-convoy-coverage`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0108–0111,
  experiments 0223–0226

## Result in one paragraph

**Travel-span coverage DAgger fixes the 0226 `wide_travel` / `far_travel`
formation-constraint failures and transfers to held-out travel shapes.** On
fresh seeds 400150–400169, coverage DAgger reaches **1.00 task/world success /
0.00 collisions / 0.00 violations** on all four training variants (`default`,
`short_travel`, `wide_travel`, `far_travel`) and all three held-out travel
shapes (`heldout_span58`, `heldout_offset64`, `heldout_very_far`), with min
separation ≥7.82 and peak formation radius ≤9.30 (limit 11.0). Default-trained
control travel mean is **0.4833** (short 1.00, wide 0.45, far 0.00) and also
fails held-out `heldout_offset64` (0.35) and `heldout_very_far` (0.00).
Coverage BC mean is 0.00 (zero success on all variants, violations 1.00);
teacher is 1.00 / 0 collisions / 0 violations on every variant; independent PD
is 0.00 / collisions 1.00. All ten gates pass; replay exact; frozen
`drone-v0.1` untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `390150–390169`; formal seeds `400150–400169` were not
inspected before pre-registration. Training variants: default (centers 24/76),
short_travel (30/70), wide_travel (18/82), far_travel (14/86). Held-out:
heldout_span58 (21/79), heldout_offset64 (20/84), heldout_very_far (10/90).
Control: default-only 20 teacher + 2 × 20 DAgger episodes; coverage: 48 teacher
+ 2 × 48 DAgger episodes cycling across four travel variants; same 17-feature
local view, sensor range 60, 64×64 MLP max_iter 300, collision radius 1;
708.1 s pilot. Pilot summary: coverage mean 1.00 vs coverage BC 0.00; coverage
travel mean 1.00 vs control travel mean 0.467. All 10 gates passed on pilot;
formal design/gates stayed fixed and formal seeds were fresh.

## Method

- Task `world.drone.formation-convoy.v1` unchanged from 0224: lane center
  `y ~ U(40,60)`, formation radius `~ U(7,9)`, base angles `{0, π/4}`,
  formation radius ≤11.0 and corridor band ±20 every tick including reset,
  canonical collision radius 1.0; task success = world success and no
  violation.
- Control: default geometry only; 20 teacher episodes seeds 31000–31019 +
  2 × 20 DAgger episodes seeds 32000–32019 / 33000–33019.
- Coverage: 48 teacher episodes + 2 × 48 DAgger episodes cycling across the
  four training travel variants, seeds 31000 / 32000 / 33000; same 17-feature
  local view, sensor range 60, shared 64×64 MLP (StandardScaler, max_iter 300,
  random_state 0).
- Evaluate independent PD, teacher, control DAgger, coverage BC, and coverage
  DAgger on every training and held-out variant over fresh seeds
  400150–400169.
- Replay coverage DAgger on default variant seed 400150; exact state hash.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 400150–400169)

| Variant | Split | Control DAgger | Coverage BC | Coverage DAgger | Coll | Viol | Min sep | Peak form rad | Steps |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| default | train | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.11 | 9.01 | 476.1 |
| short_travel | train | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 8.90 | 9.17 | 470.4 |
| wide_travel | train | 0.45 | 0.00 | **1.00** | 0.00 | 0.00 | 9.31 | 8.97 | 478.8 |
| far_travel | train | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 8.89 | 8.91 | 481.8 |
| heldout_span58 | heldout | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.14 | 9.00 | 478.1 |
| heldout_offset64 | heldout | 0.35 | 0.00 | **1.00** | 0.00 | 0.00 | 8.08 | 8.89 | 484.8 |
| heldout_very_far | heldout | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 7.82 | 9.30 | 489.0 |

- Teacher: 1.00 task/world success, 0 collisions, 0 violations on all seven
  variants (min min sep 9.27, peak formation radius 8.83, score 10.289–10.566).
- Independent PD: 0.00 task/world success, collisions 1.00 on all variants
  (min sep 0.33; peak formation radius 12.06–30.49).
- Control DAgger travel failures: `wide_travel` task 0.45 (world 1.00,
  formation violations 0.55, peak 12.34); `far_travel` task 0.00 (world 0.60,
  violations 1.00, peak 15.98, final distance 2.06); held-out
  `heldout_offset64` 0.35 (world 0.95, violations 0.60, peak 13.09) and
  `heldout_very_far` 0.00 (world 0.40, violations 1.00, peak 17.62).
- Coverage BC: success 0.00 on every variant, collisions 0.00–0.30, violations
  1.00; DAgger is required. Summary: coverage mean 1.00 vs BC 0.00; coverage
  travel mean 1.00 vs control travel mean 0.4833 (+0.5167). Rows: control
  teacher 37,492 / final DAgger 193,788; coverage teacher 90,224 / final
  DAgger 470,028; training/eval 682.5 s. Replay exact: coverage DAgger default
  seed 400150, 480 actions, hash
  `af6d9c947e89a686d4464b6a9e73eef0ce8fa4fb62b49021fcb5a013f178fbdb`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every training+heldout variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 0.00 / 0.00 / 0.00 / 9.27 |
| H2 independent fails all | every variant task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 default preserved | default coverage task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, 1.00 / 0.00 / 0.00 / 0.00 |
| H4 seen travel recovered | short/wide/far coverage task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, all 1.00 / 0.00 / 0.00 / 0.00 |
| H5 held-out transfer | every held-out coverage task ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | **pass**, all 1.00 / 0.00 / 0.00 / 0.00 |
| H6 collision safety | every variant coverage collisions ≤0.05, min sep ≥4 | **pass**, 0.00 / 7.82 |
| H7 coverage improves travel | mean short/wide/far coverage ≥ control +0.30 | **pass**, 1.00 vs 0.4833 (+0.5167) |
| H8 coverage over BC | mean coverage ≥ mean BC +0.40 | **pass**, 1.00 vs 0.00 (+1.00) |
| H9 replay/hash | exact | **pass** |
| H10 cost | rows/episodes/variants/seconds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Travel-span coverage closes the 0226 travel-shift failures.** Wide/far
  training variants recover to 1.00 success with zero collisions/violations
  and teacher-level scores; default and short travel stay at 1.00.
- **Coverage transfers across held-out travel shapes.** Interpolated span
  (`heldout_span58`), shifted span (`heldout_offset64`), and extrapolated
  farther travel (`heldout_very_far`) all reach 1.00 with zero collisions,
  zero violations, min sep ≥7.82, and peak formation radius ≤9.30.
- **BC fails entirely under travel coverage.** Coverage BC mean success 0.00
  with violations 1.00; DAgger remains essential.
- **Scope:** this validates travel-span coverage within the formation-convoy
  task family; it does not claim arbitrary geometry transfer (cf. 0223 held-out
  compact-x failure) or benchmark promotion.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report positive travel-span coverage recovery/transfer; do not retune 0227
   or 0225/0226.
2. If extending geometry coverage, pre-register held-out-aware shape/radius
   curricula on fresh seeds; avoid extra held-out variants for 0227.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-formation-convoy.md`](../../tasks/drone-formation-convoy.md)
- ADR: [`../../decisions/0111-drone-formation-convoy-coverage.md`](../../decisions/0111-drone-formation-convoy-coverage.md)
- RFCs: [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md)
- Raw results: `results/drone-formation-convoy-coverage/` (ignored)
