# ADR 0129 — Test 2×-budget offline recovery-flight-log velocity coverage

- **Status:** accepted; **mixed** (0245; 8/10 gates pass; H5 all-variant recovery
  and H6 recovery safety fail; doubling recovery budget lifts mean success
  0.5333 → 0.9000 and most variants to 1.00, but reverse-target variants remain
  0.55/0.60 with collisions/formation/timeouts and held-out vertical has 0.05
  corridor violations; no retuning; frozen `drone-v0.1` untouched; no benchmark
  freeze)
- **Date:** 2026-12-23
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0116, ADR 0118,
  ADR 0124, ADR 0125, ADR 0126, ADR 0127, ADR 0128,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0231–0244

## Context

0244 tested offline recovery-flight-log velocity coverage at 75 recovery
episodes over 15 variants and failed H5/H6 with recovery mean 0.5333 (clean
0.0222, matched 0.0000). Its Next called out a broader offline recovery
curriculum as a new pre-registration. We doubled the recovery and matched-clean
offline budgets while keeping the same variants, perturbation levels
`{0,0.5,1.0,1.5}`, architecture, evaluation grid, and pre-registered H1–H10
gates to test scaling and whether safe held-out velocity transfer is reached.

A pilot on validation seeds 760150–760169 used clean 150 episodes (224,492
rows), row-matched clean 220 episodes (329,264 rows), and recovery 150 episodes
(334,704 rows). Recovery mean 0.8278; clean/matched 0.0000; reverse variants
were 0.30 timeouts and held-out vertical 0.85 with 0.15 corridor violations;
H5/H6 failed. Formal pre-registration kept the design/gates and fixed fresh
seeds 770150–770169.

## Decision

Add experiment/code 0245 with:

- Task and variant set unchanged from 0244: 15 training variants (11 base +
  four extrapolation velocities), evaluation on default + four extrap-train +
  four held-out velocities.
- Offline recovery log: clean teacher labels; executed action plus seeded
  Gaussian noise at cycling levels `{0,0.5,1.0,1.5}` clipped to `[-1,1]`; zero
  online student queries.
- 2× budget conditions: clean 150 episodes, row-matched clean 220 episodes,
  recovery 150 episodes; shared 17-feature local view, sensor range 60, shared
  64×64 MLP max_iter 300.
- Evaluate independent PD, teacher, clean BC, row-matched clean BC, recovery BC
  on fresh seeds 770150–770169; replay recovery BC default seed 770150.
- Same pre-registered H1–H10 as 0244; no task/world core changes, frozen
  `drone-v0.1` untouched, no benchmark freeze.

## Consequences

- Formal 0245: recovery mean 0.9000 (extrap 0.8875, held-out 0.8875) vs clean
  0.0111 and matched 0.0000; recovery-minus-clean +0.8889,
  recovery-minus-matched +0.9000.
- Six variants reach 1.00 task/world / 0 collisions / 0 violations: default,
  extrap_very_slow, extrap_fast, extrap_vertical_high, heldout_slow_mid,
  heldout_fast_extrap. heldout_vertical_extrap is 0.95 task / 1.00 world with
  0.05 corridor violations (min sep 10.048, peak 10.528).
- Reverse bottleneck: extrap_reverse_fast 0.55 / world 0.55 with 0.05
  collisions / 0.05 formation violations / min sep 0.964 / peak 11.120 / score
  5.7524; heldout_reverse_extrap 0.60 / world 0.60 with 0 collisions/violations
  but min sep 1.089 / peak 10.974 and timeouts (score 6.2538).
- Clean 150 BC mean 0.0111 and matched clean 220 BC mean 0.0000 with 0.75–1.00
  violations; peaks up to 73.863/56.346.
- Teacher 1.00 / 0 / 0 all; independent 0.00 / collisions 1.00 all.
- H1–H4, H7–H10 pass; **H5, H6 fail**; `positive = false`. Replay exact:
  recovery BC default seed 770150, 391 actions, hash
  `336bfbc79c41f4f034f982bf867386dcf2fc76235e4234b8e2a64f7fb6fa2ca0`.
- Rows clean 224,492 / matched 329,264 / recovery 334,704; 492.8 s.
- Doubling offline recovery budget improves coverage strongly but reverse-target
  recovery and safety margin remain open; report mixed and do not retune. A
  reverse-focused offline curriculum or alternative offline algorithm is a new
  pre-registration. Frozen `drone-v0.1` unchanged; no benchmark freeze.

## Alternatives

- **Keep 75-episode design from 0244.** Rejected: 0244 already reported
  mean 0.533; this experiment explicitly tests the 2× scope condition on fresh
  seeds.
- **Lower H5/H6 or drop reverse velocities.** Rejected: would hide real reverse
  failure/timeout and safety-margin results.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
