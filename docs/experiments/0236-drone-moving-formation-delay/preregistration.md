# Experiment 0236 — Moving-formation actuation-delay sweep

- **Status:** preregistered
- **Date:** 2026-12-21
- **Type:** world #2 / moving-formation actuation-delay robustness sweep
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_delay.py`
- **CLI:** `python -m fabline drone-moving-formation-delay`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0053, RFC 0052, RFC 0048, RFC 0046, ADR 0067, ADR 0108,
  ADR 0114, ADR 0115–0119, experiments 0225, 0228–0231

## Question

Does the deterministic RFC 0053 per-drone FIFO actuation-delay queue preserve
the moving-formation scripted teacher and the clean-trained 17-feature local
DAgger policy? Where do delay tolerances break, how do independent PD, hover,
random, and local BC behave across delays, and does applied-action replay stay
exact under nonzero delay?

## Pilot (disclosed)

Pilot eval seeds `580150–580169`; formal seeds `590150–590169` were not
inspected before this pre-registration. RFC 0053 contract: queue length
`delay_steps`, initial zeros `(4,2)`, oldest requested action applied each
tick; zero delay exact existing immediate behavior; applied actions logged for
replay; no canonical state/RNG change. Delays
`{0,1,2,3,5,8,10,12,15,20,25,30}`. Task `world.drone.moving-formation.v1`
unchanged from 0231/0232 (formation radius ≤11, corridor band ±20, canonical
collision radius 1, target velocity `(0.6,0)`); clean local BC/DAgger trained
at delay 0 with 20 teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000
(rows 30,000 → 176,500, MLP 64×64 max_iter 300, sensor range 60). Pilot 698.1 s.

| Delay | Teacher | Local BC | Local DAgger | DAgger coll | DAgger viol | DAgger min sep | DAgger peak rad |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.84 | 10.28 |
| 1 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.83 | 10.29 |
| 2 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.81 | 10.31 |
| 3 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.79 | 10.33 |
| 5 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.74 | 10.37 |
| 8 | 1.00 | 0.00 | 0.95 | 0.05 | 0.00 | 0.99 | 10.43 |
| 10 | 1.00 | 0.00 | 0.95 | 0.05 | 0.00 | 0.99 | 10.47 |
| 12 | 1.00 | 0.00 | 0.95 | 0.05 | 0.00 | 0.99 | 10.51 |
| 15 | 1.00 | 0.00 | 0.85 | 0.15 | 0.00 | 0.95 | 10.60 |
| 20 | 1.00 | 0.00 | **0.90** | 0.05 | 0.05 | 0.96 | 11.34 |
| 25 | 1.00 | 0.00 | 0.00 | 1.00 | 0.85 | 0.87 | 13.08 |
| 30 | 0.00 | 0.00 | 0.00 | 0.70 | 1.00 | 0.81 | 17.46 |

Pilot details: teacher at delay 25 is 1.00/0 collisions/0 violations/min sep
10.01/peak 10.78, then at 30 fails 0.00 with collisions 0.05/violations 1.00/
min sep 0.96/peak 13.08. Independent PD is 0.00 / collisions 1.00 at all
delays; hover and random are 0.00 at all delays (random collisions 0.40,
violations 1.00). Local BC is 0.00 with collisions 0.60–0.90 and violations
1.00 at all delays. Local DAgger at 20 has world success 0.95 / task 0.90 /
collisions 0.05 / violations 0.05 / min sep 0.96 / peak 11.34. Pilot replay
local DAgger delay 20 seed 580150: 380 actions, exact hash
`17c964b56658f0be34f0f166b8f0af773838de9fc1795d3bf908f82ae261dc23`.
Pilot gates H1–H5 and H7–H9 pass; H6 local DAgger robust through delay 20
fails (0.90 success / 0.05 collisions / 0.05 violations at delay 20). Formal
design/gates are unchanged and formal seeds are fresh.

## Method

- RFC 0053 deterministic queue `delay_steps`: per-drone/tick action array
  requested by policy; initial queue of `delay_steps` zero `(4,2)` arrays;
  pop oldest -> `DroneWorld.step`, append requested action; zero delay applies
  immediately; no canonical state/RNG changes; applied actions logged in
  `DroneReplay` with `delay_steps` metadata.
- Task `world.drone.moving-formation.v1` unchanged from 0231/0232: moving
  targets translate at constant velocity (RFC 0048); formation radius ≤11.0
  and corridor band ±20 checked every tick including reset; canonical
  collision radius 1.0; task success = world success and no formation/corridor
  violation.
- Train clean 17-feature local-view BC/DAgger on default moving geometry at
  delay 0: 20 teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000; shared
  64×64 MLP (StandardScaler, max_iter 300, random_state 0), sensor range 60.
- Evaluate teacher, independent PD, hover, random, local BC, and local DAgger
  across delays `{0,1,2,3,5,8,10,12,15,20,25,30}` on fresh seeds 590150–590169.
- Replay local DAgger at delay 20 seed 590150; exact canonical state hash of
  recorded applied actions.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher zero delay | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 |
| H2 independent zero delay fails | task ≤0.20, collisions ≥0.80 |
| H3 local DAgger zero delay | task ≥0.80, collisions ≤0.05, violations ≤0.05 |
| H4 local BC zero delay fails | task ≤0.20 |
| H5 teacher robust through delay 20 | every delay ≤20 teacher task ≥0.80, collisions ≤0.05, violations ≤0.05 |
| H6 local DAgger robust through delay 20 | every delay ≤20 local DAgger task ≥0.80, collisions ≤0.05, violations ≤0.05 |
| H7 teacher max-delay breaks | delay 30 teacher task ≤0.20 |
| H8 replay/hash | exact (local DAgger delay 20 seed 590150) |
| H9 cost | rows/seeds/delays/seconds reported |

## Freeze rule

- All gates pass: teacher/local DAgger tolerances through delay 20 mapped with
  exact delay contract; no benchmark freeze.
- H6 fail: local DAgger delay tolerance narrower than teacher or constraint
  violation; report mixed/negative honestly, no test tuning.
- H1/H3/H4/H5/H7 fail: task/contract or teacher benchmark invalid; report.
- H2 fail: collision discrimination invalid; report.
- H8/H9 fail: determinism/reporting issue; fix before interpreting.
- Do not tune queue semantics, delays, training budgets, features, gates, or
  formal seeds on test; do not retune 0231–0235.

## Do not

- Change canonical state/physics/collision or frozen `drone-v0.1`.
- Add hidden queue state outside config/metadata; no global RNG.
- Freeze a benchmark or mix drone/factory scores.
