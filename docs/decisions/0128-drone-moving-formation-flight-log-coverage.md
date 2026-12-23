# ADR 0128 — Test offline recovery-flight-log velocity coverage for moving formation

- **Status:** accepted; **mixed** (0244; 8/10 gates pass; H5 all-variant recovery
  and H6 recovery safety fail; recovery-log BC improves mean success from clean
  0.0222 / row-matched 0.0000 to 0.5333 and default to 0.95, but hard held-out
  variants remain unsafe; no retuning; frozen `drone-v0.1` untouched; no
  benchmark freeze)
- **Date:** 2026-12-23
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0116, ADR 0118,
  ADR 0124, ADR 0125, ADR 0126, ADR 0127, [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0231–0243

## Context

0243 showed that purely offline recovery flight logs — clean teacher labels
on trajectories reached under action perturbations `{0,0.5,1.0,1.5}` — match
teacher control on default moving formation with 30 episodes (63,736 rows)
and zero online student queries, while clean logs fail. 0240 showed online
coverage DAgger over 15 variants reaches 1.00 on default + extrap-train +
held-out velocities. The open question was whether the same offline recovery
mechanism extends to the 15-variant velocity coverage set and transfers to
fresh held-out velocities without DAgger.

A pilot on validation seeds 740150–740169 trained clean 75-episode log BC
(112,264 rows), row-matched clean 110-episode BC (164,656 rows), and recovery
75-episode BC cycling 15 variants × perturbation levels (167,012 rows). Clean
mean 0.0056, matched 0.0000, recovery 0.5500; H5/H6 failed. Formal
pre-registration kept the design/gates and fixed fresh seeds 750150–750169.

## Decision

Add experiment/code 0244 with:

- Task `world.drone.moving-formation.v1` unchanged; 15-variant training set
  and 9-variant evaluation set from 0240.
- Offline recovery log: clean teacher labels; executed teacher action plus
  deterministic seeded Gaussian noise at cycling levels `{0,0.5,1.0,1.5}`
  clipped to `[-1,1]`; zero online student queries.
- Conditions: clean 75-episode log BC, row-matched clean 110-episode log BC,
  recovery 75-episode log BC; shared 17-feature local view, sensor range 60,
  shared 64×64 MLP max_iter 300.
- Evaluate independent PD, teacher, clean BC, row-matched clean BC, recovery
  BC on default + four extrap-train + four held-out velocities over fresh seeds
  750150–750169; replay recovery BC default seed 750150.
- Pre-registered H1–H10 (teacher/independent, clean/matched weak, recovery
  all-variant clean, recovery safety/constraints, recovery over clean/matched,
  replay/hash, cost); no task/world core changes, frozen `drone-v0.1`
  untouched, no benchmark freeze.

## Consequences

- Formal 0244: recovery mean 0.5333 (extrap 0.6000, held-out 0.3625) vs clean
  0.0222 and matched 0.0000; recovery-minus-clean +0.5111, recovery-minus-matched
  +0.5333.
- Recovery default 0.95 with 0.05 collisions / 0.00 violations (min sep 0.963,
  peak 10.702, score 9.7605); extrap_very_slow 0.80/0.05 formation;
  extrap_vertical_high 0.80 task / 1.00 world / 0.20 formation;
  extrap_reverse_fast 0.55 with 0.10 collisions / 0.30 formation;
  heldout_slow_mid 0.80/0.05 formation; heldout_fast_extrap 0.15 with 0.85
  collisions / 0.85 formation (peak 57.87); heldout_vertical_extrap 0.45 task /
  1.00 world with 0.25 formation / 0.50 corridor; heldout_reverse_extrap 0.05
  with 0.20 collisions / 0.50 formation; extrap_fast 0.25 with 0.75 collisions
  / 0.75 formation (peak 40.72).
- Clean BC mean 0.0222; matched clean 0.0000 with 1.00 collisions/violations
  across all nine. Teacher 1.00 / 0 / 0 all; independent 0.00 / collisions 1.00
  all.
- H1–H4, H7–H10 pass; **H5, H6 fail**; `positive = false`. Replay exact:
  recovery BC default seed 750150, 759 actions, hash
  `8c513ddb567361fdc2892f0c38d665c91f054f07377f5aed2fe5e1ab67011308`.
- Rows clean 112,264 / matched 164,656 / recovery 167,012; 532.3 s.
- Offline recovery logs help across variants but cannot replace 0240 online
  coverage DAgger at this budget; report mixed and do not retune. A broader
  offline curriculum is a new pre-registration. Frozen `drone-v0.1` unchanged;
  no benchmark freeze.

## Alternatives

- **Increase recovery episodes or variant-specific perturbation schedules.**
  Deferred to a new pre-registration; formal design stayed at the
  pre-registered 75-episode budget.
- **Lower H5/H6 or drop hard held-out velocities.** Rejected: would tune on
  formal seeds and hide collision/constraint failures.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
