# Experiment 0246 — Reverse-weighted offline recovery-flight-log velocity coverage for moving formation

- **Status:** preregistered
- **Date:** 2026-12-23
- **Type:** world #2 / reverse-weighted offline recovery-flight-log velocity coverage
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_flight_log_coverage_reverse.py`
- **CLI:** `python -m fabline drone-moving-formation-flight-log-coverage-reverse`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0116, ADR 0118,
  ADR 0124, ADR 0125, ADR 0126, ADR 0127, ADR 0128, ADR 0129,
  experiments 0231–0245

## Question

Does weighting the two reverse-training variants (`reverse_target`,
`extrap_reverse_fast`) 3× in the 2× offline recovery-flight-log schedule close
the reverse-target bottleneck seen in 0245 while preserving all other variants
and safety/constraints under the same H1–H10 gates?

## Pilot (disclosed)

Pilot validation seeds `780150–780169`; formal seeds `790150–790169` were not
inspected before pre-registration. Task contract unchanged from 0231/0232; 15
training variants and 9 evaluation variants from 0240; 17-feature local view,
sensor range 60, shared 64×64 MLP max_iter 300, training seed start 31000.
Offline log collection has `student_queries=0`; labels are clean teacher
actions; executed actions add seeded Gaussian noise `N(0, level)` clipped to
`[-1,1]` cycling `{0,0.5,1.0,1.5}` (per-episode RNG `(seed, 0x0FF1)`).
Conditions: clean 150 episodes uniform schedule (224,492 rows), row-matched
clean 220 episodes uniform (329,264 rows), recovery 150 episodes with a
19-entry weighted schedule (each non-reverse variant once, both reverse
variants 3×; 327,848 rows). Pilot 651.1 s.

| Variant | Velocity | Split | Teacher | Clean | Matched | Recovery | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | base | 1.00 | 0.00 | 0.00 | 0.95 | 0.05 | 0.00 | 0.95 | 10.60 |
| extrap_very_slow | (0.15,0) | extrap_train | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.14 | 10.47 |
| extrap_fast | (1.5,0) | extrap_train | 1.00 | 0.00 | 0.00 | 0.35 | 0.65 | 0.65 | 0.86 | 38.22 |
| extrap_vertical_high | (0,0.4) | extrap_train | 1.00 | 0.00 | 0.00 | 0.35 | 0.00 | 0.65 | 9.24 | 10.35 |
| extrap_reverse_fast | (-1.2,0) | extrap_train | 1.00 | 0.00 | 0.00 | 0.35 | 0.65 | 0.30 | 0.94 | 15.28 |
| heldout_slow_mid | (0.2,0) | heldout | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.15 | 10.47 |
| heldout_fast_extrap | (1.6,0) | heldout | 1.00 | 0.00 | 0.00 | 0.35 | 0.65 | 0.65 | 0.85 | 50.20 |
| heldout_vertical_extrap | (0,0.45) | heldout | 1.00 | 0.00 | 0.00 | 0.35 | 0.00 | 0.65 | 9.17 | 10.38 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.65 | 0.92 | 22.97 |

Pilot summary: clean 0.0000, matched 0.0000, recovery 0.5222 (extrap 0.5125,
heldout 0.4250); recovery-minus-clean and recovery-minus-matched +0.5222.
Reverse weighting unexpectedly degrades most non-reverse variants compared
with 0245 uniform 150-episode recovery (mean 0.9000); teacher 1.00 / 0 / 0
all nine; independent 0.00 / collisions 1.00 all. Pilot replay recovery BC
default seed 780150: 381 actions, exact hash
`3c8c96793a9fb89cd3a06730c9c434d971322bc88357b1308bf6e2f9d6576495`.
Pilot H1–H4, H7–H10 pass; H5/H6 fail. Formal design/gates unchanged and
formal seeds fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232; 15 training
  variants and 9 evaluation variants from 0240.
- Offline recovery log: clean teacher labels; executed teacher action plus
  deterministic seeded Gaussian noise at cycling levels `{0,0.5,1.0,1.5}`
  clipped to `[-1,1]`; zero online student queries.
- Conditions: clean 150-episode uniform log BC; row-matched clean 220-episode
  uniform log BC; recovery 150-episode log BC with weighted 19-entry variant
  schedule (13 non-reverse variants once, `reverse_target` and
  `extrap_reverse_fast` 3× each); shared 64×64 MLP max_iter 300, sensor range
  60.
- Evaluate independent PD, teacher, clean-log BC, row-matched clean BC, and
  recovery-log BC on default + four extrap-train + four held-out velocities
  over fresh seeds 790150–790169; replay recovery BC default seed 790150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

Same H1–H10 as 0244/0245:

| Gate | Threshold |
|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails all | every eval variant task ≤0.20, collisions ≥0.80 |
| H3 clean log BC weak | clean mean success over 9 ≤0.20 |
| H4 matched clean BC weak | row-matched clean mean success over 9 ≤0.20 |
| H5 recovery all variants clean | every eval variant recovery BC task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H6 recovery safety and constraints | every eval variant recovery BC collisions ≤0.05, min sep ≥4, formation/corridor violations ≤0.05 |
| H7 recovery over clean | mean recovery success over 9 ≥ mean clean +0.40 |
| H8 recovery over matched clean | mean recovery success over 9 ≥ mean matched +0.40 |
| H9 replay/hash | exact (recovery BC default seed 790150) |
| H10 cost | rows/episodes/variants/perturbation levels/seconds reported |

## Freeze rule

- All gates pass: reverse-weighted offline recovery logs fix reverse coverage
  and preserve all variants; report positive; no benchmark freeze.
- Any gate fails: report mixed/negative honestly without test tuning; do not
  lower gates or retune weights, budgets, variants, or seeds on formal test.
- H1/H2 fail: task/baseline invalid; report.
- H3/H4 fail: clean logs unexpectedly strong; report.
- H9/H10 fail: determinism/reporting issue; fix before interpreting.
- Do not retune 0231–0245; do not tune on formal seeds.

## Do not

- Change canonical state/physics/collision/replay or frozen `drone-v0.1`.
- Add hidden state, new features, or new mechanics.
- Freeze a benchmark or mix drone/factory scores.
