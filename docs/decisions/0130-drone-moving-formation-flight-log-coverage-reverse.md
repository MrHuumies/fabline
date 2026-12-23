# ADR 0130 — Test reverse-weighted offline recovery-flight-log velocity coverage

- **Status:** accepted; **negative/mixed** (0246; 8/10 gates pass; H5/H6 fail;
  reverse weighting drops mean recovery success to 0.6111 from 0245 uniform
  0.9000, reverse variants 0.10/0.00 and fast/vertical 0.60; clean/matched 0.0;
  no retuning; frozen `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-23
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0116, ADR 0118,
  ADR 0124, ADR 0125, ADR 0126, ADR 0127, ADR 0128, ADR 0129,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0231–0245

## Context

0245 showed 2× uniform offline recovery logs reach mean 0.9000 but reverse
variants remain 0.55/0.60 (H5/H6 fail). A natural next pre-registration was
reverse-weighted variant sampling: keep the same 2× budget (150 recovery
episodes), perturbation levels, architecture, eval set, and gates, but give
`reverse_target` and `extrap_reverse_fast` 3× episodes in the recovery log
(19-entry schedule) while clean/matched clean logs stay uniform.

A pilot on validation seeds 780150–780169 produced recovery mean 0.5222
(fast/vertical 0.35, reverse 0.35/0.00), worse than 0245 uniform; H5/H6
failed. Formal pre-registration kept the design/gates and fixed fresh seeds
790150–790169.

## Decision

Add experiment/code 0246 with:

- Task and 15-train/9-eval variant set unchanged from 0244/0245.
- Offline recovery log: clean teacher labels; executed teacher action plus
  seeded Gaussian noise at cycling levels `{0,0.5,1.0,1.5}` clipped to
  `[-1,1]`; zero online student queries.
- Conditions: clean 150-episode uniform log BC, row-matched clean 220-episode
  uniform log BC, recovery 150-episode log BC with 19-entry weighted schedule
  (13 non-reverse variants once, `reverse_target` and `extrap_reverse_fast`
  3× each); shared 64×64 MLP max_iter 300, sensor range 60.
- Evaluate independent PD, teacher, clean BC, row-matched clean BC, recovery BC
  on default + four extrap-train + four held-out velocities over fresh seeds
  790150–790169; replay recovery BC default seed 790150.
- Same H1–H10 as 0244/0245; no task/world core changes, frozen `drone-v0.1`
  untouched, no benchmark freeze.

## Consequences

- Formal 0246: recovery mean 0.6111 (extrap 0.5750, held-out 0.5500) vs 0245
  uniform 0.9000; clean/matched clean 0.0000; recovery-minus-clean/matched
  +0.6111.
- Only default, extrap_very_slow, heldout_slow_mid reach 1.00 (0 collisions/
  violations). extrap_fast and heldout_fast_extrap 0.60 with 0.40 collisions/
  0.40 formation violations (peaks 37.762/49.889); extrap_vertical_high and
  heldout_vertical_extrap 0.60 task / 1.00 world with 0.40 corridor violations;
  extrap_reverse_fast 0.10 with 0.90 collisions/0.30 formation (peak 15.333);
  heldout_reverse_extrap 0.00 with 1.00 collisions/0.40 formation (peak 22.940).
- Teacher 1.00 / 0 / 0 all; independent 0.00 / collisions 1.00 all.
- H1–H4, H7–H10 pass; **H5, H6 fail**; `positive = false`. Replay exact:
  recovery BC default seed 790150, 382 actions, hash
  `0e496f9220452ef1fdbeaa1bc0e10c0ad0e9d2b6e91ade42bff4f8d90193d09d`.
- Rows clean 224,492 / matched 329,264 / recovery 327,848; 626.5 s.
- Reverse oversampling is a negative method result: it fails to fix reverse and
  degrades other variants. Uniform 0245 remains the best offline recovery
  coverage result; report negative/mixed, do not retune weights. Frozen
  `drone-v0.1` unchanged; no benchmark freeze.

## Alternatives

- **Try a different reverse weight (e.g., 2×) or combine with clean episodes.**
  Rejected: additional weight tuning on the same line is likely overfitting;
  a structured per-variant curriculum or alternative offline algorithm should
  be a new pre-registration.
- **Lower H5/H6 or drop reverse variants.** Rejected: would hide real
  collision/constraint failures.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
