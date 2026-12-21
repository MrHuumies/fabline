# ADR 0120 — Test moving-formation actuation-delay robustness

- **Status:** accepted; **mixed** result (0236; 8 of 9 gates pass; H6 local
  DAgger robust through delay 20 fails; teacher robust through delay 20 and
  breaks at 30; no gates lowered; no retuning; frozen `drone-v0.1` untouched;
  no benchmark freeze)
- **Date:** 2026-12-21
- **Related:** RFC 0053, RFC 0052, RFC 0048, RFC 0046, ADR 0067, ADR 0108,
  ADR 0114, ADR 0115–0119, [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0225,
  0228–0231, 0236

## Context

0231/0232 introduced and learned the moving-formation convoy task; 0233/0234
mapped geometry/target-velocity robustness and coverage recovery; 0235 tested
RFC 0052 observation noise and was mixed. RFC 0053 defines a deterministic
per-drone FIFO actuation-delay queue, tested on static formation convoy in
0230, but had not been tested on moving formation. The natural next axis was to
apply the same queue to the moving-formation policy and sweep delay 0–30.

A disclosed pilot on validation seeds 580150–580169 showed teacher 1.00
through delay 25 and break at 30; local DAgger 1.00 through delay 5, 0.95 at
8–12, 0.85 at 15, 0.90 task with 0.05 collisions/0.05 violations at 20, then
collapse at 25–30. Pilot gates H1–H5 and H7–H9 passed; H6 failed. The formal
pre-registration fixed fresh seeds 590150–590169, delays
`{0,1,2,3,5,8,10,12,15,20,25,30}`, and unchanged gates.

## Decision

Add experiment/code 0236 with:

- RFC 0053 deterministic per-drone action queue of length `delay_steps`:
  initial zeros `(4,2)` for `delay_steps` ticks; each tick the policy requests an
  action, oldest queued action is applied to `DroneWorld.step`, requested
  action is appended; zero delay applies immediately; no canonical state/RNG
  changes; applied actions logged in `DroneReplay` with `delay_steps` metadata.
- Task `world.drone.moving-formation.v1` unchanged from 0231/0232 (target
  velocity `(0.6,0)`, formation radius `<=11.0`, corridor band ±20, canonical
  collision radius 1.0); clean 17-feature local-view BC/DAgger trained at delay
  0 (20 teacher + 2 × 20 DAgger episodes seeds 31000/32000/33000; shared 64×64
  MLP max_iter 300, sensor range 60).
- Evaluate teacher, independent PD, hover, random, local BC, local DAgger over
  delays `{0,1,2,3,5,8,10,12,15,20,25,30}` on fresh formal seeds 590150–590169;
  replay local DAgger at delay 20 seed 590150.
- Pre-registered H1–H9; no task/world core changes; frozen `drone-v0.1`
  untouched; no benchmark freeze.

## Consequences

- Formal 0236: teacher 1.00 task/world / 0 collisions / 0 violations through
  delay 20 (min sep 9.93 / peak 10.04 at 0, peak 10.37 at 20); delay 25 world
  1.00 / task 0.95 / 0 collisions / 0.05 formation violations / min sep 9.90 /
  peak 11.03; delay 30 task 0.00 / world 0.00 / collisions 0.05 / formation
  violations 0.90 / peak 13.35.
- Local DAgger: delay 0–3 task/world 0.95 with collisions 0.05 / zero
  violations (min sep 0.96, peak 10.75–10.79); delay 5 1.00 / 0 collisions / 0
  violations (min sep 9.57, peak 10.82); delay 8–10 0.95 with collisions 0.05;
  delay 12 0.85 with collisions 0.15; delay 15 task 0.75 / world 0.80 /
  collisions 0.20 / formation violations 0.05 / peak 11.00; delay 20 task 0.65
  / world 0.95 / collisions 0.05 / formation violations 0.30 / min sep 0.93 /
  peak 11.69 / 480.6 steps / score 9.7618; delay 25 task 0.00 / world 0.20 /
  collisions 0.80 / violations 0.80 / peak 13.35; delay 30 task 0.00 /
  collisions 0.85 / violations 1.00 / peak 15.30.
- Local BC delay 0 task 0.05 / collisions 0.40 / violations 0.95; delays 1–30
  task 0.00 / collisions 0.55–0.85 / violations 1.00. Independent PD 0.00 /
  collisions 1.00 all delays; hover/random 0.00 all delays (random collisions
  0.25, violations 1.00).
- H1–H5 and H7–H9 pass; **H6 local DAgger robust through delay 20 fails**;
  `positive = false`.
- Replay exact: local DAgger delay 20 seed 590150, 381 actions, hash
  `daf5e5aa53d456730dea02f216cea87fb463c4e6d33af0ae2abaf99cc51a1d5c`.
- Training/eval 692.8 s; rows teacher 30,000 / DAgger 176,500; 20 seeds × 12
  delays. Pilot 580150–580169 replicated the mixed pattern (local DAgger 0.90 /
  0.05 collisions / 0.05 violations at delay 20).
- RFC 0053 delay contract is deterministic and replay-exact on moving formation;
  learned delay tolerance is narrower than teacher tolerance; do not retune
  0236. Frozen `drone-v0.1` unchanged; no benchmark freeze.

## Alternatives

- **Tune delays/budgets or gates to make H6 pass.** Rejected: would tune on
  test; report mixed delay tolerance as-is.
- **Delay-aware training in same slice.** Deferred to a new pre-registration on
  fresh seeds; 0236 trains clean at delay 0 to map transfer tolerance.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
