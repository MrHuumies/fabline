# ADR 0121 — Test delay-augmented DAgger for moving-formation control

- **Status:** accepted; **positive delay recovery + held-out transfer** (0237;
  all 12 gates pass; delay-augmented DAgger 1.00 task/world success / 0
  collisions / 0 violations on every delay 0–20 including held-out
  interpolation delays; robust mean 1.00 vs control 0.905 and delayed BC 0.46;
  no retuning; frozen `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-21
- **Related:** RFC 0053, RFC 0052, RFC 0048, RFC 0046, ADR 0067, ADR 0108,
  ADR 0114, ADR 0115–0120, [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0225,
  0228–0231, 0236–0237

## Context

0236 mapped moving-formation actuation-delay tolerance and was mixed: teacher
was robust through delay 20 and broke at 30, while clean-trained local DAgger
degraded at delay 15 (0.75 task / 0.20 collisions) and delay 20 (0.65 task /
0.30 formation violations) and failed H6 robust-through-20. The natural
follow-up was delay-augmented DAgger training across a subset of delays, with
held-out interpolation delays to test transfer rather than only fitting training
delays.

A disclosed pilot on validation seeds 600150–600169 trained 50 teacher + 2 × 50
DAgger episodes cycling delays `{0,2,8,12,20}`. Delayed DAgger reached 1.00
through delay 20 with zero collisions/violations; delayed BC was strong at low
delays (0.95 at 0–2) but fell to 0.00 at delay 20; control was 0.995 robust
mean. The final gates were fixed before formal pre-registration around the
observed baseline behavior, and fresh formal seeds 610150–610169 were used.

## Decision

Add experiment/code 0237 with:

- Task contract `world.drone.moving-formation.v1` unchanged from 0231/0232
  (RFC 0048 target velocity `(0.6,0)`, formation radius `<=11.0`, corridor band
  ±20, canonical collision radius 1.0).
- RFC 0053 deterministic FIFO queue applied in training data collection and
  evaluation; no canonical state/RNG changes; applied actions recorded in
  `DroneReplay` with delay metadata.
- Control: clean delay-0 17-feature local BC/DAgger, 20 teacher + 2 × 20 DAgger
  episodes seeds 31000/32000/33000.
- Delay-augmented: 50 teacher + 2 × 50 DAgger episodes cycling training delays
  `{0,2,8,12,20}` (10 episodes/delay/round), same architecture/seed blocks;
  teacher labels requested action, student actions pass through the delay queue.
- Evaluate teacher, independent PD, control DAgger, delayed BC, delayed DAgger
  on fresh seeds 610150–610169 at delays
  `{0,1,2,3,5,8,10,12,15,20,25,30}`; held-out interpolation delays
  `{1,3,5,10,15}`; replay delayed DAgger at delay 20 seed 610150.
- Pre-registered H1–H12 (teacher/independent/control/BC references, teacher and
  delayed DAgger robust through delay 20, held-out transfer, high-delay floor,
  delayed DAgger over BC, replay/hash, cost); no task/world core changes,
  frozen `drone-v0.1` untouched, no benchmark freeze.

## Consequences

- Formal 0237: delayed DAgger 1.00 task/world success / 0 collisions / 0
  formation/corridor violations at every delay 0–20 (min sep 9.62–10.00, peak
  formation radius 9.97–10.39, steps 365.6–380.2, score 10.2622–10.2632),
  including held-out delays `{1,3,5,10,15}`. At delay 25 it is 0.05 task /
  collisions 0.45 / formation violations 0.70; at 30 0.00 / collisions 0.90 /
  violations 1.00.
- Control DAgger: 0.95 at delays 0–5, 0.90 at 8–12, 0.80 at 15 (0.20
  collisions), 0.80 task / 0.90 world at 20 (0.10 collisions, 0.10 formation
  violations, peak 11.61), fails at 25–30. Delayed BC: 0.80–0.85 at 0–3,
  0.55 at 5, 0.45 at 8, 0.20 at 10, 0.10 at 12, 0.05 at 15, 0.00 at 20–30
  (collisions 1.00).
- Teacher 1.00 / 0 collisions / 0 violations through delay 25, breaks at 30
  (0.00 / formation violations 1.00 / peak 13.19). Independent PD 0.00 /
  collisions 1.00 all delays.
- Summary: control robust mean (delays ≤20) 0.9050 vs delayed 1.0000 vs delayed
  BC 0.4600; high-delay mean (15,20) control 0.8000 vs delayed 1.0000; delayed
  all-delay mean 0.8375 vs delayed BC 0.3833. All twelve gates pass.
- Replay exact: delayed DAgger delay 20 seed 610150, 367 actions, hash
  `27bd3daebdbd39f2a10e592f594555e7fba0bd5d66a780211b7b1f10d1b80526`.
- Training/eval 751.3 s; rows control teacher 30,000 / DAgger 176,500; delayed
  teacher 74,580 / DAgger 368,672; 20 seeds × 12 delays.
- Delay-augmented DAgger closes the 0236 delay-15/20 failures and transfers to
  held-out interpolation delays; BC remains insufficient under delay;
  extrapolation at 25/30 remains outside robust range. Frozen `drone-v0.1`
  unchanged; no benchmark freeze.

## Alternatives

- **Tune delays/budgets or gates to fit 0236.** Rejected: 0236 is closed
  evidence; use a new pre-registered delay-augmented experiment.
- **Include held-out delays in training.** Rejected: would remove the
  interpolation transfer test; held-out delays stayed excluded.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
