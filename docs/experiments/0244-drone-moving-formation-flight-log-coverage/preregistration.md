# Experiment 0244 — Offline recovery-flight-log velocity coverage for moving formation

- **Status:** preregistered
- **Date:** 2026-12-23
- **Type:** world #2 / offline recovery-flight-log velocity coverage + held-out transfer
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_flight_log_coverage.py`
- **CLI:** `python -m fabline drone-moving-formation-flight-log-coverage`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0116, ADR 0118,
  ADR 0124, ADR 0125, ADR 0126, ADR 0127, experiments 0231–0243

## Question

Can purely offline recovery flight logs — clean moving-teacher labels on
state trajectories reached under seeded action perturbations — extend the
0243 zero-query recovery result across the 15-variant extrapolation-velocity
coverage set and transfer to four fresh held-out velocities? Does recovery
coverage outperform clean-log and row-matched clean-log BC at the same
offline budget?

## Pilot (disclosed)

Pilot validation seeds `740150–740169`; formal seeds `750150–750169` were not
inspected before pre-registration. Task contract unchanged from 0231/0232:
15 training variants (11 0233 variants + four extrapolation velocities
`(0.15,0), (1.5,0), (0,0.4), (-1.2,0)`), evaluation on default + four
`extrap_train` + four fresh `heldout` velocities `(0.2,0)`, `(1.6,0)`,
`(0,0.45)`, `(-1.4,0)`, 17-feature local view, sensor range 60, shared 64×64
MLP max_iter 300, training seed start 31000.

Offline log collection: no online student queries (`student_queries=0`);
clean moving-teacher actions are labels; executed actions are teacher actions
plus seeded Gaussian noise `N(0, level)` clipped to `[-1,1]`, cycling
perturbation levels `{0.0,0.5,1.0,1.5}` across episodes (per-episode RNG
`(seed, 0x0FF1)`). Conditions:

- `clean_log_bc`: 75 clean episodes cycling 15 variants (112,264 rows).
- `clean_matched_bc`: 110 clean episodes (164,656 rows) to row-match recovery.
- `recovery_log_bc`: 75 recovery episodes cycling 15 variants × perturbation
  levels (167,012 rows).

Pilot 503.8 s:

| Variant | Velocity | Split | Teacher | Clean | Matched | Recovery | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | base | 1.00 | 0.05 | 0.00 | 0.75 | 0.20 | 0.05 | 0.96 | 11.15 |
| extrap_very_slow | (0.15,0) | extrap_train | 1.00 | 0.00 | 0.00 | 0.75 | 0.00 | 0.10 | 9.48 | 11.72 |
| extrap_fast | (1.5,0) | extrap_train | 1.00 | 0.00 | 0.00 | 0.50 | 0.50 | 0.50 | 0.87 | 41.33 |
| extrap_vertical_high | (0,0.4) | extrap_train | 1.00 | 0.00 | 0.00 | 0.90 | 0.00 | 0.10 | 9.71 | 12.17 |
| extrap_reverse_fast | (-1.2,0) | extrap_train | 1.00 | 0.00 | 0.00 | 0.60 | 0.15 | 0.25 | 0.92 | 12.67 |
| heldout_slow_mid | (0.2,0) | heldout | 1.00 | 0.00 | 0.00 | 0.55 | 0.00 | 0.10 | 9.47 | 11.67 |
| heldout_fast_extrap | (1.6,0) | heldout | 1.00 | 0.00 | 0.00 | 0.50 | 0.50 | 0.50 | 0.89 | 51.09 |
| heldout_vertical_extrap | (0,0.45) | heldout | 1.00 | 0.00 | 0.00 | 0.40 | 0.00 | 0.60 | 9.73 | 12.22 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 1.00 | 0.00 | 0.00 | 0.00 | 0.50 | 0.60 | 0.97 | 13.62 |

Pilot summary: clean all mean 0.0056 (extrap 0.00), matched clean all mean
0.0000, recovery all mean 0.5500 (extrap 0.6875, heldout 0.3625);
recovery-minus-clean +0.5444, recovery-minus-matched +0.5500. Teacher 1.00 /
0 / 0 all nine; independent 0.00 / collisions 1.00 all. Pilot replay recovery
BC default seed 740150: 401 actions, exact hash
`ab470065d4c2e85fde011ea8acb4b0affed03d21c62c52171cf876e534395c55`.
Pilot H1–H4, H7–H10 pass; H5 all-variant recovery and H6 recovery safety fail.
Formal design/gates unchanged and formal seeds fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232; 15-variant
  training set and 9-variant evaluation set from 0240.
- Offline recovery log: clean teacher labels; executed teacher action plus
  deterministic seeded Gaussian noise at cycling levels `{0,0.5,1.0,1.5}`
  clipped to `[-1,1]`; no online student queries.
- Conditions: clean 75-episode log BC; row-matched clean 110-episode log BC;
  recovery 75-episode log BC; shared 64×64 MLP max_iter 300, sensor range 60.
- Evaluate independent PD, teacher, clean-log BC, row-matched clean BC, and
  recovery-log BC on default + four extrap-train + four held-out velocities
  over fresh seeds 750150–750169; replay recovery BC default seed 750150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent fails all | every eval variant task ≤0.20, collisions ≥0.80 |
| H3 clean log BC weak | clean BC mean success over 9 variants ≤0.20 |
| H4 matched clean BC weak | row-matched clean BC mean success over 9 variants ≤0.20 |
| H5 recovery all variants clean | every eval variant recovery BC task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 |
| H6 recovery safety and constraints | every eval variant recovery BC collisions ≤0.05, min sep ≥4, formation/corridor violations ≤0.05 |
| H7 recovery over clean | mean recovery success over 9 ≥ mean clean +0.40 |
| H8 recovery over matched clean | mean recovery success over 9 ≥ mean matched +0.40 |
| H9 replay/hash | exact (recovery BC default seed 750150) |
| H10 cost | rows/episodes/variants/perturbation levels/seconds reported |

## Freeze rule

- All gates pass: offline recovery flight logs achieve velocity coverage and
  held-out transfer; report positive; no benchmark freeze.
- Any gate fails: report mixed/negative honestly without test tuning; do not
  lower gates or retune perturbations, budgets, variants, or seeds on formal
  test.
- H1/H2 fail: task/baseline invalid; report.
- H3/H4 fail: clean logs unexpectedly strong; report.
- H9/H10 fail: determinism/reporting issue; fix before interpreting.
- Do not retune 0231–0243; do not tune on formal seeds.

## Do not

- Change canonical state/physics/collision/replay or frozen `drone-v0.1`.
- Add hidden state, new features, or new mechanics.
- Freeze a benchmark or mix drone/factory scores.
