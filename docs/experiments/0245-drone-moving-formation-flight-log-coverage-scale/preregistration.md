# Experiment 0245 — 2×-budget offline recovery-flight-log velocity coverage for moving formation

- **Status:** preregistered
- **Date:** 2026-12-23
- **Type:** world #2 / offline recovery-flight-log velocity coverage budget scale
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_flight_log_coverage_scale.py`
- **CLI:** `python -m fabline drone-moving-formation-flight-log-coverage-scale`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0116, ADR 0118,
  ADR 0124, ADR 0125, ADR 0126, ADR 0127, ADR 0128, experiments 0231–0244

## Question

Does doubling the offline recovery-flight-log budget over the 15-variant
extrapolation-velocity coverage set (150 recovery episodes and 220 row-matched
clean episodes, same perturbation levels `{0,0.5,1.0,1.5}`) reach safe
all-variant and held-out velocity transfer with the same pre-registered gates
as 0244? What is the scaling behavior of offline recovery coverage vs clean
logs?

## Pilot (disclosed)

Pilot validation seeds `760150–760169`; formal seeds `770150–770169` were not
inspected before pre-registration. Task contract unchanged from 0231/0232; 15
training variants and 9 evaluation variants from 0240; 17-feature local view,
sensor range 60, shared 64×64 MLP max_iter 300, training seed start 31000.
Offline log collection has `student_queries=0`; labels are clean teacher
actions; executed actions add seeded Gaussian noise `N(0, level)` clipped to
`[-1,1]` cycling `{0,0.5,1.0,1.5}` with per-episode RNG `(seed, 0x0FF1)`.
Conditions: clean 150 episodes (224,492 rows), row-matched clean 220 episodes
(329,264 rows), recovery 150 episodes (334,704 rows). Pilot 571.9 s.

| Variant | Velocity | Split | Teacher | Clean | Matched | Recovery | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | base | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.94 | 9.99 |
| extrap_very_slow | (0.15,0) | extrap_train | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.60 | 10.22 |
| extrap_fast | (1.5,0) | extrap_train | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.85 | 9.72 |
| extrap_vertical_high | (0,0.4) | extrap_train | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.90 | 10.53 |
| extrap_reverse_fast | (-1.2,0) | extrap_train | 1.00 | 0.00 | 0.00 | 0.30 | 0.00 | 0.00 | 1.06 | 10.55 |
| heldout_slow_mid | (0.2,0) | heldout | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.91 | 10.15 |
| heldout_fast_extrap | (1.6,0) | heldout | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.83 | 9.74 |
| heldout_vertical_extrap | (0,0.45) | heldout | 1.00 | 0.00 | 0.00 | 0.85 | 0.00 | 0.15 | 9.91 | 10.63 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 1.00 | 0.00 | 0.00 | 0.30 | 0.00 | 0.00 | 1.08 | 10.97 |

Pilot summary: clean all mean 0.0000, matched clean all mean 0.0000, recovery
all mean 0.8278 (extrap 0.8250, heldout 0.7875); recovery-minus-clean and
recovery-minus-matched +0.8278. Reverse variants are timeouts (world success
0.30, no collisions/violations, min sep ~1.06); `heldout_vertical_extrap` has
0.15 corridor violations (world success 1.00). Teacher 1.00 / 0 / 0 all nine;
independent 0.00 / collisions 1.00 all. Pilot replay recovery BC default seed
760150: 388 actions, exact hash
`1f4e926eb00a45961100026792030101de7a518052621b6af54d0fa779b1c4cb`.
Pilot H1–H4, H7–H10 pass; H5/H6 fail. Formal design/gates unchanged and
formal seeds fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232; 15 training
  variants and 9 evaluation variants from 0240.
- Offline recovery log: clean teacher labels; executed teacher action plus
  deterministic seeded Gaussian noise at cycling levels `{0,0.5,1.0,1.5}`
  clipped to `[-1,1]`; zero online student queries.
- Conditions: clean 150-episode log BC; row-matched clean 220-episode log BC;
  recovery 150-episode log BC (same episode and perturbation-level scaling as
  0244 at 2× budget); shared 64×64 MLP max_iter 300, sensor range 60.
- Evaluate independent PD, teacher, clean-log BC, row-matched clean BC, and
  recovery-log BC on default + four extrap-train + four held-out velocities
  over fresh seeds 770150–770169; replay recovery BC default seed 770150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

Same H1–H10 as 0244:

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
| H9 replay/hash | exact (recovery BC default seed 770150) |
| H10 cost | rows/episodes/variants/perturbation levels/seconds reported |

## Freeze rule

- All gates pass: 2× offline recovery logs achieve safe velocity coverage and
  held-out transfer; report positive; no benchmark freeze.
- Any gate fails: report mixed/negative honestly without test tuning; do not
  lower gates or retune budgets, levels, variants, or seeds on formal test.
- H1/H2 fail: task/baseline invalid; report.
- H3/H4 fail: clean logs unexpectedly strong; report.
- H9/H10 fail: determinism/reporting issue; fix before interpreting.
- Do not retune 0231–0244; do not tune on formal seeds.

## Do not

- Change canonical state/physics/collision/replay or frozen `drone-v0.1`.
- Add hidden state, new features, or new mechanics.
- Freeze a benchmark or mix drone/factory scores.
