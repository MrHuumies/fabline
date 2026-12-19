# Experiment 0230 — Actuation-delay contract and formation-convoy delay sweep

- **Status:** preregistered
- **Date:** 2026-12-19
- **Type:** world #2 / deterministic actuation-delay contract + formation-convoy sweep
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy_delay.py`
- **CLI:** `python -m fabline drone-formation-convoy-delay`
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0053, RFC 0052, RFC 0048, RFC 0046, ADR 0067, ADR 0108,
  ADR 0113, ADR 0114, experiments 0225, 0228–0229

## Question

Does a deterministic per-drone FIFO actuation-delay queue preserve the
formation-convoy scripted teacher and the clean-trained 17-feature local
DAgger policy? Where do delay tolerances break, how do independent PD, hover,
random, and local BC behave across delays, and does applied-action replay stay
exact under nonzero delay?

## Pilot (disclosed)

Pilot eval seeds `450150–450169`; formal seeds `460150–460169` were not
inspected before pre-registration. RFC 0053 contract: queue length
`delay_steps`, initial zeros, oldest requested action applied each tick; zero
delay exact existing immediate behavior; applied actions logged for replay.
Delays `{0,1,2,3,5,8,10,12,15,20,25,30}`. Task `world.drone.formation-convoy.v1`
unchanged (formation radius ≤11, corridor band ±20, canonical collision radius
1); clean local BC/DAgger trained at delay 0 with 20 teacher + 2 × 20 DAgger
episodes seeds 31000/32000/33000 (rows 37,492 → 193,788, MLP 64×64
max_iter 300, sensor range 60). Pilot 702.3 s.

| Delay | Teacher | Local BC | Local DAgger | DAgger coll | DAgger viol | DAgger min sep | DAgger peak rad |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.14 | 9.08 |
| 1 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.15 | 9.08 |
| 2 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.16 | 9.08 |
| 3 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.16 | 9.08 |
| 5 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.19 | 9.08 |
| 8 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.24 | 9.12 |
| 10 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.26 | 9.22 |
| 12 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.23 | 9.53 |
| 15 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.01 | 10.06 |
| 20 | 1.00 | 0.00 | **0.85** | 0.00 | 0.15 | 5.58 | 11.07 |
| 25 | 1.00 | 0.00 | 0.00 | 0.20 | 0.95 | 0.76 | 21.43 |
| 30 | 0.00 | 0.00 | 0.00 | 0.95 | 1.00 | 0.09 | 37.15 |

Pilot details: teacher at 25 is 1.00/0 collisions/0 violations/min sep 9.43/
peak 9.03, then at 30 fails 0.00/0 collisions/violations 0.90/peak 12.75.
Independent PD is 0.00/1.00 collisions at all delays; hover and random are
0.00 at all delays (random collisions 0.10, violations 1.00). Local BC is
0.00/0.20–0.65 collisions/violations 1.00 at all delays. Local DAgger at 20
has world success 1.00/task 0.85/violations 0.15/min sep 5.58/peak 11.07.
Pilot replay local DAgger delay 20 seed 450150: 462 actions, exact. Pilot
gates H1–H5 and H7–H9 pass; H6 local DAgger robust through delay 20 fails
(0.85 success/0.15 violations at delay 20). Formal design/gates stay unchanged
and formal seeds are fresh.

## Method

- RFC 0053 deterministic queue `delay_steps`: per-drone/tick action array
  requested by policy; initial queue of `delay_steps` zero `(4,2)` arrays;
  pop oldest -> `DroneWorld.step`, append requested action; zero delay applies
  immediately; no canonical state/RNG changes; applied actions logged in
  `DroneReplay` with `delay_steps` metadata.
- Task `world.drone.formation-convoy.v1` unchanged from 0224: formation radius
  ≤11.0 and corridor band ±20 every tick including reset; canonical collision
  radius 1.0; task success = world success and no formation/corridor violation.
- Train clean 17-feature local-view BC/DAgger on default formation geometry at
  delay 0: 20 teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000; shared
  64×64 MLP (StandardScaler, max_iter 300, random_state 0), sensor range 60.
- Evaluate teacher, independent PD, hover, random, local BC, and local DAgger
  across delays `{0,1,2,3,5,8,10,12,15,20,25,30}` on fresh seeds 460150–460169.
- Replay local DAgger at delay 20 seed 460150; exact canonical state hash of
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
| H8 replay/hash | exact (local DAgger delay 20 seed 460150) |
| H9 cost | rows/seeds/delays/seconds reported |

## Freeze rule

- All gates pass: teacher/local DAgger tolerances through delay 20 mapped with
  exact delay contract; no benchmark freeze.
- H6 fail: local DAgger delay tolerance narrower than teacher or formation
  constraint violation; report mixed/negative honestly, no test tuning.
- H1/H3/H4/H5/H7 fail: task/contract or teacher benchmark invalid; report.
- H2 fail: collision discrimination invalid; report.
- H8/H9 fail: determinism/reporting issue; fix before interpreting.
- Do not tune queue semantics, delays, training budgets, features, gates, or
  formal seeds on test; do not retune 0225/0228/0229.

## Do not

- Change canonical state/physics/collision or frozen `drone-v0.1`.
- Add hidden queue state outside config/metadata; no global RNG.
- Freeze a benchmark or mix drone/factory scores.
