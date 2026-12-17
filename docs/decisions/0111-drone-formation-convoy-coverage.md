# ADR 0111 — Test travel-span coverage DAgger for formation-convoy policy

- **Status:** accepted; **positive** travel-span coverage recovery and held-out
  transfer (0227; all 10 gates pass); coverage DAgger 1.00 on all training and
  held-out variants with 0 collisions/violations; default control travel mean
  0.4833, coverage BC 0.00; no retuning; frozen `drone-v0.1` untouched; no
  benchmark freeze
- **Date:** 2026-12-17
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0108–0111,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-formation-convoy.md), experiments 0223–0227

## Context

0226 tested the default-trained local DAgger formation policy across geometry
variants and was mixed: lane and formation-radius shifts transferred cleanly,
but travel-span shifts broke the formation-radius constraint (`wide_travel`
task 0.50, `far_travel` 0.00; zero collisions, peaks 12.53/16.16). The natural
follow-up was a coverage curriculum over travel spans, with held-out travel
shapes to test transfer rather than only fitting training variants.

A disclosed pilot on validation seeds 390150–390169 used four training travel
variants (`default` 24/76, `short_travel` 30/70, `wide_travel` 18/82,
`far_travel` 14/86) and three held-out shapes (`heldout_span58` 21/79,
`heldout_offset64` 20/84, `heldout_very_far` 10/90). Coverage DAgger reached
1.00 on all seven with zero collisions/violations; control travel mean was
0.467 and coverage BC 0.00. The pre-registration kept the design/gates and
fixed fresh formal seeds 400150–400169.

## Decision

Add experiment/code 0227 with:

- Task `world.drone.formation-convoy.v1` unchanged from 0224 (formation radius
  ≤11.0, corridor band ±20, canonical collision radius 1.0).
- Control: default-only 20 teacher + 2 × 20 DAgger episodes seeds
  31000/32000/33000 (same 17-feature local view, sensor range 60, shared
  64×64 MLP max_iter 300).
- Coverage: 48 teacher + 2 × 48 DAgger episodes cycling across four training
  travel variants, same architecture/features/seed blocks; held-out variants
  excluded from training.
- Evaluate independent PD, teacher, control DAgger, coverage BC, coverage
  DAgger on all seven variants over fresh seeds 400150–400169; replay coverage
  DAgger default seed 400150.
- Pre-registered H1–H10 (teacher robust, independent fails, default preserved,
  seen travel recovered, held-out transfer, collision safety, coverage improves
  travel, coverage over BC, replay/hash, cost); no world/task core changes,
  frozen `drone-v0.1` untouched, no benchmark freeze.

## Consequences

- Formal 0227: coverage DAgger 1.00 task/world success / 0 collisions / 0
  violations on all four training variants and all three held-out travel shapes
  (min sep ≥7.82, peak formation radius ≤9.30, score 10.289–10.566).
- Control travel mean 0.4833 (short 1.00, wide 0.45, far 0.00); control fails
  held-out offset64 0.35 and held-out very_far 0.00. Coverage BC mean 0.00
  (violations 1.00, collisions 0.00–0.30). Teacher 1.00 / 0 / 0 all variants;
  independent 0.00 / collisions 1.00 all variants. All ten gates pass.
- Replay exact: coverage DAgger default seed 400150, 480 actions, hash
  `af6d9c947e89a686d4464b6a9e73eef0ce8fa4fb62b49021fcb5a013f178fbdb`.
- Training/eval 682.5 s; rows control 37,492/193,788, coverage 90,224/470,028;
  4 training + 3 held-out variants × 20 seeds × 5 policies.
- Travel-span coverage closes the 0226 travel failures and transfers to
  interpolated/shifted/extrapolated held-out travel shapes; BC remains
  insufficient; scope is the travel-span family (not arbitrary geometry
  transfer).

## Alternatives

- **Add travel variants to 0226 or retune its gates.** Rejected: 0226 is
  closed historical evidence; use a new pre-registered coverage experiment.
- **Include held-out shapes in training.** Rejected: would remove the transfer
  test; held-out variants stayed excluded.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable;
  any promotion requires a future benchmark version.
