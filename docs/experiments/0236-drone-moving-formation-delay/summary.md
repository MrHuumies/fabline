# Experiment 0236 — Moving-formation actuation-delay sweep

- **Status:** complete (**mixed**: 8 of 9 gates pass; H6 local DAgger robust
  through delay 20 fails; teacher robust through delay 20, marginal at 25,
  breaks at 30; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-21
- **Type:** world #2 / moving-formation actuation-delay robustness sweep
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_delay.py`
- **CLI:** `python -m fabline drone-moving-formation-delay`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0053, RFC 0052, RFC 0048, RFC 0046, ADR 0067, ADR 0108,
  ADR 0114, ADR 0115–0120, experiments 0225, 0228–0231

## Result in one paragraph

**The RFC 0053 actuation-delay queue is deterministic and replay-exact on the
moving-formation task, but the learned local DAgger policy's delay tolerance is
narrower than the scripted teacher's.** On fresh seeds 590150–590169, the
teacher stays 1.00 task/world success / 0 collisions / 0 violations through
delay 20, is 0.95 task / 1.00 world / 0 collisions / 0.05 formation
violations at delay 25 (min sep 9.90 / peak 11.03), and breaks at delay 30
(0.00 task/world / collisions 0.05 / formation violations 0.90 / peak 13.35).
Clean-trained local DAgger is 0.95 at delays 0–3 (`0.05` collisions, zero
violations), 1.00 at delay 5, 0.95 with `0.05` collisions at 8–10, 0.85 with
`0.15` collisions at 12, then **falls to 0.75 task / 0.80 world** at delay 15
(`0.20` collisions, `0.05` formation violations) and **0.65 task / 0.95 world**
at delay 20 (`0.05` collisions, `0.30` formation violations, min sep 0.93,
peak formation radius 11.69 > 11 limit), failing **H6 local DAgger robust
through delay 20**. From delay 25 onward local DAgger fails (delay 25 world
0.20 / task 0.00 / collisions 0.80 / violations 0.80 / peak 13.35; delay 30
task 0.00 / collisions 0.85 / violations 1.00 / peak 15.30). Local BC is near
zero at all delays (0.05 at delay 0, 0.00 otherwise; collisions 0.40–0.85,
violations 0.95–1.00); independent PD fails all delays (0.00 / collisions
1.00); hover and random fail all delays (random collisions 0.25, violations
1.00). Eight of nine gates pass; `positive = false`; no retuning; replay
exact; frozen `drone-v0.1` untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `580150–580169`; formal seeds `590150–590169` were not
inspected before pre-registration. RFC 0053 contract: fixed per-drone FIFO
queue of `delay_steps` `(4,2)` action arrays initialized to zeros; each tick
the policy requests an action, the oldest queued action is applied to
`DroneWorld.step`, and the requested action is appended; zero delay applies
immediately; applied actions are logged in `DroneReplay` with `delay_steps`
metadata; canonical state/physics/collision unchanged.

Task `world.drone.moving-formation.v1` unchanged from 0231/0232; clean local
BC/DAgger trained at delay 0 with 20 teacher + 2 × 20 DAgger episodes seeds
31000/32000/33000 (rows 30,000 → 176,500), shared 64×64 MLP max_iter 300,
sensor range 60, collision radius 1. Delays
`{0,1,2,3,5,8,10,12,15,20,25,30}`; pilot 698.1 s.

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

Pilot details: teacher at delay 25 1.00 / 0 collisions / 0 violations / min
sep 10.01 / peak 10.78; at delay 30 0.00 / collisions 0.05 / violations 1.00 /
min sep 0.96 / peak 13.08. Independent PD 0.00 / collisions 1.00 all delays;
hover/random 0.00 all delays (random collisions 0.40, violations 1.00); local
BC 0.00 with collisions 0.60–0.90 and violations 1.00. Pilot replay local
DAgger delay 20 seed 580150: 380 actions, exact hash
`17c964b56658f0be34f0f166b8f0af773838de9fc1795d3bf908f82ae261dc23`.
Pilot gates H1–H5 and H7–H9 pass; H6 fails (local DAgger 0.90 success /
0.05 collisions / 0.05 violations at delay 20). Formal design/gates stayed
unchanged; formal seeds were fresh.

## Method

- RFC 0053 deterministic queue `delay_steps`: initial zero actions, oldest
  queued action applied to `DroneWorld.step`, requested action appended;
  zero-delay immediate behavior; no canonical state/RNG changes; applied
  actions recorded in `DroneReplay` with `delay_steps` metadata.
- Task `world.drone.moving-formation.v1` unchanged from 0231/0232: moving
  targets translate at constant velocity (RFC 0048); formation radius ≤11.0
  and corridor band ±20 checked every tick including reset; canonical collision
  radius 1.0; task success = world success and no formation/corridor violation.
- Train clean 17-feature local-view BC/DAgger on default moving geometry at
  delay 0: 20 teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000; shared
  64×64 MLP (StandardScaler, max_iter 300, random_state 0), sensor range 60.
- Evaluate teacher, independent PD, hover, random, local BC, local DAgger across
  delays `{0,1,2,3,5,8,10,12,15,20,25,30}` on fresh seeds 590150–590169.
- Replay local DAgger at delay 20 seed 590150; exact canonical state hash of
  recorded applied actions.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 590150–590169)

Task success by delay:

| Delay | Teacher | Local BC | Local DAgger | DAgger world | DAgger coll | DAgger viol | DAgger min sep | DAgger peak rad |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.00 | 0.05 | 0.95 | 0.95 | 0.05 | 0.00 | 0.96 | 10.75 |
| 1 | 1.00 | 0.00 | 0.95 | 0.95 | 0.05 | 0.00 | 0.96 | 10.76 |
| 2 | 1.00 | 0.00 | 0.95 | 0.95 | 0.05 | 0.00 | 0.96 | 10.78 |
| 3 | 1.00 | 0.00 | 0.95 | 0.95 | 0.05 | 0.00 | 0.96 | 10.79 |
| 5 | 1.00 | 0.00 | **1.00** | 1.00 | 0.00 | 0.00 | 9.57 | 10.82 |
| 8 | 1.00 | 0.00 | 0.95 | 0.95 | 0.05 | 0.00 | 0.97 | 10.88 |
| 10 | 1.00 | 0.00 | 0.95 | 0.95 | 0.05 | 0.00 | 0.97 | 10.91 |
| 12 | 1.00 | 0.00 | 0.85 | 0.85 | 0.15 | 0.00 | 0.97 | 10.95 |
| 15 | 1.00 | 0.00 | **0.75** | 0.80 | 0.20 | 0.05 | 0.98 | 11.00 |
| 20 | 1.00 | 0.00 | **0.65** | 0.95 | 0.05 | 0.30 | 0.93 | 11.69 |
| 25 | 0.95 | 0.00 | 0.00 | 0.20 | 0.80 | 0.80 | 0.95 | 13.35 |
| 30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.85 | 1.00 | 0.87 | 15.30 |

- **Teacher:** 1.00 / 1.00 / 0 collisions / 0 violations at delays 0–20
  (delay 0 min sep 9.93 / peak 10.04; delay 20 min sep 9.93 / peak 10.37);
  delay 25 world 1.00 / task 0.95 / collisions 0 / formation violations 0.05 /
  min sep 9.90 / peak 11.03; delay 30 task 0.00 / world 0.00 / collisions 0.05
  / formation violations 0.90 / min sep 0.99 / peak 13.35.
- **Local DAgger:** delay 0–3 task/world 0.95 with collisions 0.05 and zero
  violations (min sep 0.96, peak 10.75–10.79, 433 steps, score 9.7603); delay
  5 task/world 1.00 / 0 collisions / 0 violations (min sep 9.57, peak 10.82,
  377.4 steps, score 10.2614); delay 8–10 0.95/0.95 with collisions 0.05 and
  zero violations; delay 12 0.85/0.85 with collisions 0.15; delay 15
  task 0.75 / world 0.80 / collisions 0.20 / formation violations 0.05 /
  min sep 0.98 / peak 11.00; delay 20 task 0.65 / world 0.95 / collisions
  0.05 / formation violations 0.30 / min sep 0.93 / peak 11.69 / 480.6 steps
  / score 9.7618; delay 25 task 0.00 / world 0.20 / collisions 0.80 /
  violations 0.80 / peak 13.35; delay 30 task 0.00 / collisions 0.85 /
  violations 1.00 / peak 15.30.
- **Local BC:** delay 0 task 0.05 / collisions 0.40 / violations 0.95; delays
  1–30 task 0.00 / collisions 0.55–0.85 / violations 1.00; min sep 0.03–0.82;
  peak formation radius 66.81–83.13. **Independent PD:** 0.00 task/world /
  collisions 1.00 all delays; violations 0.30–0.60. **Hover/random:** 0.00 all
  delays (random collisions 0.25, violations 1.00).
- Summary: rows teacher 30,000 / DAgger 176,500; 20 seeds × 12 delays;
  training/eval 692.8 s. Replay exact: local DAgger delay 20 seed 590150, 381
  actions, hash
  `daf5e5aa53d456730dea02f216cea87fb463c4e6d33af0ae2abaf99cc51a1d5c`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher zero delay | task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | **pass**, 1.00 / 1.00 / 0.00 / 0.00 / 0.00 / 9.93 |
| H2 independent zero delay fails | task ≤0.20, collisions ≥0.80 | **pass**, 0.00 / 1.00 |
| H3 local DAgger zero delay | task ≥0.80, collisions ≤0.05, violations ≤0.05 | **pass**, 0.95 / 0.05 / 0.00 |
| H4 local BC zero delay fails | task ≤0.20 | **pass**, 0.05 |
| H5 teacher robust through delay 20 | every delay ≤20 task ≥0.80, collisions ≤0.05, violations ≤0.05 | **pass**, teacher 1.00 / 0 / 0 through delay 20 |
| H6 local DAgger robust through delay 20 | every delay ≤20 task ≥0.80, collisions ≤0.05, violations ≤0.05 | **fail**, delay 15 task 0.75 / collisions 0.20 / violations 0.05; delay 20 task 0.65 / violations 0.30 (peak 11.69 > 11) |
| H7 teacher max-delay breaks | delay 30 teacher task ≤0.20 | **pass**, 0.00 |
| H8 replay/hash | exact | **pass** |
| H9 cost | rows/seeds/delays/seconds reported | **pass** |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **RFC 0053 actuation-delay contract works and replays exactly on moving
  formation.** Zero-delay behavior reproduces immediate-action moving formation;
  applied-action replay at delay 20 is exact; canonical state/physics/collision
  are unchanged.
- **Teacher delay tolerance is wider than the learned policy's.** Teacher stays
  1.00/0/0 through delay 20 and is only marginal at 25 (0.95 task / 0.05
  formation violations), breaking at 30. Local DAgger is clean at delay 5
  (1.00/0/0) but already has 0.05 collisions at delays 0–3 and 8–10, then
  degrades sharply: delay 12 0.85/0.15 collisions, delay 15 0.75/0.20
  collisions, delay 20 0.65 with 0.30 formation violations (peak 11.69), and
  collapse at 25–30. H6 fails.
- **Zero-delay local DAgger is 0.95, not 1.00, on the fresh formal block.**
  Five percent collisions at zero delay appear on seeds 590150–590169 even
  though 0232's separate seeds showed 1.00; this is disclosed and still passes
  H3 (task 0.95, collisions 0.05, violations 0.00).
- **BC and trivial baselines fail everywhere.** Local BC is 0.05 at delay 0 and
  0.00 otherwise with high collisions/violations; independent PD collides
  1.00 at every delay; hover/random fail.
- **Pilot mixed pattern replicated.** Pilot local DAgger 0.90 at delay 20 with
  0.05 collisions/0.05 violations; formal 0.65/0.05/0.30 at delay 20; teacher
  1.00 through 25? pilot teacher 1.00 through 25, formal 0.95 at 25; both fail
  H6.
- **Scope:** task-layer deterministic action delay on the moving-formation
  contract; no new canonical state or benchmark freeze. Delay-aware training is
  a separate pre-registration.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report mixed delay-tolerance result and H6 failure; do not retune 0236
   delays, queue semantics, budgets, gates, or formal seeds.
2. Delay-aware training/compensation, velocity-aware observations/feedforward,
   or broader delay curriculum requires a new pre-registration on fresh seeds.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- RFC: [`../../rfcs/0053-drone-actuation-delay.md`](../../rfcs/0053-drone-actuation-delay.md)
- ADR: [`../../decisions/0120-drone-moving-formation-delay.md`](../../decisions/0120-drone-moving-formation-delay.md)
- Raw results: `results/drone-moving-formation-delay/` (ignored)
