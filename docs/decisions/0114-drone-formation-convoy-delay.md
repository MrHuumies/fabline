# ADR 0114 — Add deterministic drone actuation-delay contract and test 0230

- **Status:** accepted; **mixed** result (0230; 8 of 9 gates pass; H6 local
  DAgger robust through delay 20 fails at 0.90 success / 0.10 formation
  violations; teacher robust through 25 and breaks at 30; no gates lowered; no
  retuning; frozen `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-19
- **Related:** RFC 0053, RFC 0052, RFC 0048, RFC 0046, ADR 0067, ADR 0108,
  ADR 0113,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-formation-convoy.md), experiments 0225,
  0228–0230

## Context

The drone world had wind robustness, sensor-range sweeps, observation-noise
contract (RFC 0052, 0228/0229), and delayed-report tasks, but no explicit
actuation-delay contract for control actions. The world card lists
actuator-delay coverage as open. A deterministic task-layer FIFO action queue
lets us map delay tolerance for the scripted formation teacher and the learned
local BC/DAgger policy without changing canonical state or physics.

## Decision

Add RFC 0053 and experiment/code 0230:

- RFC 0053 deterministic per-drone action queue of length `delay_steps`:
  initial zeros `(4,2)` for `delay_steps` ticks; each tick the policy requests an
  action, oldest queued action is applied to `DroneWorld.step`, requested action
  is appended; zero delay applies immediately; no canonical state/RNG changes;
  applied actions logged in `DroneReplay` with `delay_steps` metadata.
- Task `world.drone.formation-convoy.v1` unchanged from 0224; clean 17-feature
  local-view BC/DAgger trained at delay 0 (20 teacher + 2 × 20 DAgger episodes
  seeds 31000/32000/33000; shared 64×64 MLP max_iter 300, sensor range 60,
  collision radius 1).
- Evaluate teacher, independent PD, hover, random, local BC, local DAgger over
  delays `{0,1,2,3,5,8,10,12,15,20,25,30}` on fresh formal seeds 460150–460169;
  replay local DAgger at delay 20 seed 460150.
- Pre-registered H1–H9; no task/world core changes; frozen `drone-v0.1`
  untouched; no benchmark freeze.

## Consequences

- Formal 0230: teacher 1.00 task/world / 0 collisions / 0 violations through
  delay 25 (delay 25 min sep 9.67 / peak 9.04), breaks at delay 30 (0.00 task /
  violations 0.95 / peak 12.78). Local DAgger 1.00 / 0 / 0 through delay 15,
  delay 20 0.90 task / world 1.00 / 0 collisions / formation violations 0.10 /
  min sep 5.64 / peak 11.15, delay 25 0.00 / collisions 0.10 / violations 0.95,
  delay 30 0.00 / collisions 1.00 / violations 1.00.
- Local BC 0.00 all delays (collisions 0.20–0.60, violations 0.95–1.00);
  independent PD 0.00 / collisions 1.00 all delays; hover/random 0.00 all
  delays. H1–H5 and H7–H9 pass; **H6 local DAgger robust through delay 20
  fails**; `positive = false`.
- Replay exact: local DAgger delay 20 seed 460150, 461 actions, hash
  `ed5f0ed5d1fe0436406db0932de69f6bc5a0d09bc14ce929f7a4b399b0587e9c`.
- Training/eval 700.1 s; rows teacher 37,492 / DAgger 193,788; 20 seeds × 12
  delays. Pilot 450150–450169 replicated the mixed pattern (local DAgger 0.85 /
  violations 0.15 at delay 20; teacher 1.00 through 25, 0 at 30).
- RFC 0053 delay contract is deterministic and replay-exact; learned delay
  tolerance is narrower than teacher tolerance; do not retune 0230. Frozen
  `drone-v0.1` unchanged; no benchmark freeze.

## Alternatives

- **Tune delays/budgets or gates to make H6 pass.** Rejected: would tune on
  test; report mixed delay tolerance as-is.
- **Delay-aware training in same slice.** Deferred to a new pre-registration on
  fresh seeds; 0230 trains clean at delay 0 to map transfer tolerance.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
