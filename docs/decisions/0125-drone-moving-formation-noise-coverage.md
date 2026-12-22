# ADR 0125 — Test noise-augmented extrapolation-velocity coverage DAgger for moving formation

- **Status:** accepted; **mixed** (0241; 8 of 11 gates pass; H5 clean transfer,
  H7 all-level success, H8 all-level safety fail; noisy-coverage DAgger raises
  high-noise mean success 0.00 → 0.88 and keeps default/fast at 1.00 across all
  noise levels but vertical/reverse/slow held-out variants retain formation
  violations or collisions; noisy BC 0.12 at high noise; no retuning; frozen
  `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-23
- **Related:** RFC 0052, RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0108,
  ADR 0112, ADR 0118, ADR 0119, ADR 0124, ADR 0115–0123,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0225,
  0228–0229, 0231–0241

## Context

0240 showed that expanding the 17-feature local-view coverage set to 15
variants (11 base + four extrapolation velocities) recovers clean far-velocity
control and transfers to four held-out velocities at 1.00 / 0 collisions / 0
violations. Separately, 0235 showed an observation-noise failure axis on
default moving formation: clean DAgger falls to 0.50 at noise 0.20, and noisy
DAgger improves max-noise task to 0.80 but fails all-level robustness (H8)
with 0.15 collisions / 0.10 formation violations. The open question was
whether a matched-budget noise curriculum over the 15-variant coverage set can
achieve safe all-level noise robustness and held-out velocity transfer.

A disclosed pilot on validation seeds 680150–680169 trained clean coverage
control (60 teacher + 2 × 60 DAgger episodes at noise 0) and noisy coverage
(60 teacher + 2 × 60 DAgger episodes cycling 15 variants × training noise
`{0,0.05,0.1,0.2}`). Noisy coverage raised high-noise mean success to 0.92 vs
control 0.03 but failed H5/H7/H8 with vertical/reverse/slow held-out
constraint/collision issues. The formal pre-registration kept the design/gates
and fixed fresh seeds 690150–690169.

## Decision

Add experiment/code 0241 with:

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232; RFC 0052
  deterministic local observation noise; no canonical state/hash change.
- Control: 15-variant coverage set, 60 teacher + 2 × 60 DAgger episodes at
  noise 0 (4 episodes/variant/round), seeds 31000/32000/33000.
- Noisy coverage: same 15 variants and 60 teacher + 2 × 60 DAgger episodes with
  paired deterministic schedule over training noise `{0,0.05,0.1,0.2}` (one
  episode per variant×level/round), same seeds.
- Shared 64×64 MLP max_iter 300, sensor range 60.
- Evaluate clean control DAgger, noisy coverage DAgger, and noisy BC at max
  noise on default + four heldout velocities `(0.2,0)`, `(1.6,0)`, `(0,0.45)`,
  `(-1.4,0)` at eval noise `{0,0.05,0.1,0.2}` over fresh seeds
  690150–690169; teacher/independent references; replay noisy coverage DAgger
  noise 0.20 default seed 690150.
- Pre-registered H1–H11 (teacher/independent, control clean default/heldout,
  noisy clean transfer, high-noise improvement, all-level success, all-level
  safety, noisy BC weak at high noise, replay/hash, cost); no task/world core
  changes, frozen `drone-v0.1` untouched, no benchmark freeze.

## Consequences

- Formal 0241: noisy-coverage high-noise mean task success 0.88 vs clean
  control 0.00 (+0.88) and noisy BC 0.12; control zero-noise mean 0.99 vs
  noisy 0.84.
- Noisy coverage default and `heldout_fast_extrap` `(1.6,0)` are 1.00
  task/world / 0 collisions / 0 formation+corridor violations at all four
  noise levels.
- Harder held-out variants remain unsafe/incomplete: `heldout_slow_mid`
  `(0.2,0)` 0.85/0.90/0.95/0.95 task (world 1.00) with formation violations
  0.15/0.10/0.05/0.05; `heldout_vertical_extrap` `(0,0.45)` 0.55/0.55/0.55/
  0.70 task (world 1.00) with formation violations 0.45/0.45/0.45/0.30 and
  corridor 0.00/0.00/0.00/0.05; `heldout_reverse_extrap` `(-1.4,0)` 0.80/0.85/
  0.85/0.75 task (world 1.00/1.00/1.00/0.90) with formation violations
  0.20/0.15/0.15/0.15 and noise-0.20 collisions 0.10 / min sep 0.85.
- Clean control is 1.00 at noise 0 all five but drops to 0.35/0.30/0.20/0.45/
  0.25 at noise 0.10 and 0.00 mean at noise 0.20; noisy BC high noise 0.00–0.20
  with collisions 0.65–1.00, violations 0.75–1.00, peak 37.62–77.15.
- Teacher 1.00 / 0 / 0 all five; independent PD 0.00 / collisions 1.00 all.
- H1–H4, H6, H9, H10, H11 pass; **H5, H7, H8 fail**; `positive = false`.
  Replay exact: noisy coverage DAgger noise 0.20 default seed 690150, 388
  actions, hash
  `14b4ef1c212340a2d5fdb3f6b03345435bebab1d8e4c88d051a47cae3b7d56ed`.
- Training/eval 942.4 s; rows control teacher 89,816 / DAgger 424,412; noisy
  teacher 89,816 / DAgger 551,144; 20 seeds × 5 variants × 4 noise levels.
- Noise curriculum over velocity coverage strongly improves high-noise success
  but does not achieve safe clean/all-level transfer; report mixed, do not
  retune. Frozen `drone-v0.1` unchanged; no benchmark freeze.

## Alternatives

- **Lower H7/H8 or drop hard held-out velocities.** Rejected: would tune on
  formal seeds and hide constraint/collision failures.
- **Oversample clean episodes or change noise schedule after pilot.** Deferred
  to a new pre-registration; formal design unchanged to keep the test honest.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
