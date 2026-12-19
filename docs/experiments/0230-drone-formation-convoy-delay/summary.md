# Experiment 0230 — Actuation-delay contract and formation-convoy delay sweep

- **Status:** complete (**mixed**: 8 of 9 gates pass; H6 local DAgger robust
  through delay 20 fails at 0.90 success/0.10 formation violations; teacher
  robust through 25 and breaks at 30; no benchmark freeze; frozen `drone-v0.1`
  untouched)
- **Date:** 2026-12-19
- **Type:** world #2 / deterministic actuation-delay contract + formation-convoy sweep
- **Task:** `world.drone.formation-convoy.v1`
- **Code:** `src/fabline/harness/drone_formation_convoy_delay.py`
- **CLI:** `python -m fabline drone-formation-convoy-delay`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0053, RFC 0052, RFC 0048, RFC 0046, ADR 0067, ADR 0108,
  ADR 0113, ADR 0114, experiments 0225, 0228–0229

## Result in one paragraph

**The RFC 0053 actuation-delay queue is deterministic and replay-exact, but the
learned local DAgger policy's delay tolerance is narrower than the scripted
teacher's.** On fresh seeds 460150–460169, the teacher succeeds at every delay
0–25 (1.00 task/world success / 0 collisions / 0 violations; delay 25 min sep
9.67 / peak formation radius 9.04) and breaks at delay 30 (0.00 task/world /
formation violations 0.95 / peak 12.78). Clean-trained local DAgger succeeds
1.00 / 0 / 0 through delay 15 (delay 15 min sep 9.31 / peak 10.17), then drops
at delay 20 to **0.90 task success** (world 1.00, collisions 0, formation
violations 0.10, min sep 5.64, peak 11.15 > 11 limit), failing **H6 local
DAgger robust through delay 20**. From delay 25 onward local DAgger fails
(delay 25 task 0.00 / collisions 0.10 / violations 0.95 / peak 22.96; delay 30
task 0.00 / collisions 1.00 / violations 1.00). Local BC fails at all delays
(collisions 0.20–0.60, violations 0.95–1.00); independent PD fails all delays
(0.00 / collisions 1.00); hover/random fail all delays. Eight of nine gates
pass; `positive = false`; no retuning; replay exact; frozen `drone-v0.1`
untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `450150–450169`; formal seeds `460150–460169` were not
inspected before pre-registration. RFC 0053 contract: fixed per-drone FIFO
queue of `delay_steps` `(4,2)` action arrays initialized to zeros; each tick
the policy requests an action, the oldest queued action is applied to
`DroneWorld.step`, and the requested action is appended; zero delay applies
immediately; applied actions are logged in `DroneReplay` with `delay_steps`
metadata; canonical state/physics/collision unchanged.

Task `world.drone.formation-convoy.v1` unchanged from 0224; clean local
BC/DAgger trained at delay 0 with 20 teacher + 2 × 20 DAgger episodes seeds
31000/32000/33000 (rows 37,492 → 193,788), shared 64×64 MLP max_iter 300,
sensor range 60, collision radius 1. Delays `{0,1,2,3,5,8,10,12,15,20,25,30}`;
pilot 702.3 s.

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

Pilot details: teacher at delay25 1.00 / 0 collisions / 0 violations / min sep
9.43 / peak 9.03; at delay30 0.00 / 0 collisions / violations 0.90 / peak
12.75. Independent PD 0.00 / collisions 1.00 all delays; hover/random 0.00 all
delays (random collisions 0.10, violations 1.00); local BC 0.00 with collisions
0.20–0.65 and violations 1.00. Pilot replay local DAgger delay 20 seed 450150:
462 actions, exact. Pilot gates H1–H5 and H7–H9 pass; H6 fails (local DAgger
0.85 success / 0.15 violations at delay 20). Formal design/gates stayed
unchanged; formal seeds were fresh.

## Method

- RFC 0053 deterministic queue `delay_steps`: initial zero actions, oldest
  queued action applied to `DroneWorld.step`, requested action appended;
  zero-delay immediate behavior; no canonical state/RNG changes; applied
  actions recorded in `DroneReplay` with `delay_steps` metadata.
- Task `world.drone.formation-convoy.v1` unchanged from 0224: formation radius
  ≤11.0, corridor band ±20 every tick including reset; canonical collision
  radius 1.0; task success = world success and no formation/corridor violation.
- Train clean 17-feature local-view BC/DAgger on default geometry at delay 0:
  20 teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000; shared 64×64 MLP
  (StandardScaler, max_iter 300, random_state 0), sensor range 60.
- Evaluate teacher, independent PD, hover, random, local BC, local DAgger across
  delays `{0,1,2,3,5,8,10,12,15,20,25,30}` on fresh seeds 460150–460169.
- Replay local DAgger at delay 20 seed 460150; exact canonical state hash of
  recorded applied actions.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 460150–460169)

Task success by delay:

| Delay | Teacher | Local BC | Local DAgger | DAgger coll | DAgger viol | DAgger min sep | DAgger peak rad |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.27 | 9.13 |
| 1 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.28 | 9.13 |
| 2 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.29 | 9.13 |
| 3 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.29 | 9.12 |
| 5 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.30 | 9.12 |
| 8 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.30 | 9.17 |
| 10 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.24 | 9.29 |
| 12 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.21 | 9.62 |
| 15 | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.31 | 10.17 |
| 20 | 1.00 | 0.00 | **0.90** | 0.00 | 0.10 | 5.64 | 11.15 |
| 25 | 1.00 | 0.00 | 0.00 | 0.10 | 0.95 | 0.73 | 22.96 |
| 30 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 0.11 | 39.04 |

- **Teacher:** 1.00 / 1.00 / 0 collisions / 0 violations at delays 0–25
  (delay 25 min sep 9.67 / peak 9.04); delay 30 0.00 / 0 collisions /
  violations 0.95 / min sep 4.66 / peak 12.78.
- **Local DAgger:** 1.00 / 1.00 / 0 / 0 through delay 15; delay 20 world 1.00
  / task 0.90 / collisions 0 / violations 0.10 / min sep 5.64 / peak 11.15 /
  478.4 steps / score 10.373; delay 25 world 0.00 / task 0.00 / collisions
  0.10 / violations 0.95 / min sep 0.73 / peak 22.96; delay 30 world 0.00 /
  task 0.00 / collisions 1.00 / violations 1.00 / min sep 0.11 / peak 39.04.
- **Local BC:** 0.00 all delays; collisions 0.20–0.60; violations 0.95–1.00;
  peak formation radius 41.2–55.3; min sep 0.06–0.96.
- **Independent PD:** 0.00 task/world, collisions 1.00 all delays; violations
  0.50; min sep 0.24–0.39; peak 17.3–24.1. **Hover/random:** 0.00 all delays
  (random collisions 0.35, violations 1.00, peak 55.03).
- Rows teacher 37,492 / DAgger 193,788; training/eval 700.1 s; 20 seeds × 12
  delays. Replay exact: local DAgger delay 20 seed 460150, 461 actions, hash
  `ed5f0ed5d1fe0436406db0932de69f6bc5a0d09bc14ce929f7a4b399b0587e9c`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher zero delay | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 9.60 |
| H2 independent zero delay fails | task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 local DAgger zero delay | task ≥0.80, collisions ≤0.05, violations ≤0.05 | **pass**, 1.00 / 0.00 / 0.00 |
| H4 local BC zero delay fails | task ≤0.20 | **pass**, 0.00 |
| H5 teacher robust through delay 20 | every delay ≤20 task ≥0.80, collisions ≤0.05, violations ≤0.05 | **pass**, teacher 1.00 / 0 / 0 at delays 0–20 (and 25) |
| H6 local DAgger robust through delay 20 | every delay ≤20 task ≥0.80, collisions ≤0.05, violations ≤0.05 | **fail**, delay 20 task 0.90, formation violations 0.10 (peak 11.15 > 11) |
| H7 teacher max-delay breaks | delay 30 teacher task ≤0.20 | **pass**, 0.00 |
| H8 replay/hash | exact | **pass** |
| H9 cost | rows/seeds/delays/seconds reported | **pass** |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **RFC 0053 actuation-delay contract works and replays exactly.** Zero-delay
  behavior reproduces immediate-action formation convoy; applied-action replay
  at delay 20 is exact; canonical state/physics/collision are unchanged.
- **Teacher tolerates larger delays than the learned policy.** Teacher stays
  1.00/0/0 through delay 25 and only breaks at 30 via formation-radius
  violations. Local DAgger is clean through delay 15, becomes marginal at delay
  20 (0.90 task, 0.10 formation violations, peak 11.15 > limit), and collapses
  at delay 25–30. The local policy's delay margin is narrower than the scripted
  teacher's.
- **BC fails at all delays.** Local BC has 0.00 success, collisions 0.20–0.60,
  and violations 0.95–1.00; independent PD collides 1.00 at every delay; hover
  and random fail.
- **Pilot mixed pattern replicated on formal seeds.** Pilot local DAgger 0.85 /
  violations 0.15 at delay 20; formal 0.90 / 0.10 at delay 20; both fail H6.
- **Scope:** task-layer deterministic action delay on the formation-convoy
  contract; no new canonical state or benchmark freeze. Delay-aware training is
  a separate pre-registration.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report mixed delay-tolerance result and H6 failure; do not retune 0230
   delays, queue semantics, budgets, gates, or formal seeds.
2. Delay-aware training/compensation or broader delay curriculum requires a new
   pre-registration on fresh seeds.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-formation-convoy.md`](../../tasks/drone-formation-convoy.md)
- RFC: [`../../rfcs/0053-drone-actuation-delay.md`](../../rfcs/0053-drone-actuation-delay.md)
- ADR: [`../../decisions/0114-drone-formation-convoy-delay.md`](../../decisions/0114-drone-formation-convoy-delay.md)
- Raw results: `results/drone-formation-convoy-delay/` (ignored)
