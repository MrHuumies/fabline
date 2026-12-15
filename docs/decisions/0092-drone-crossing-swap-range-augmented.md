# ADR 0092 — Use range augmentation for local separation training

- **Status:** accepted; positive range-augmented local DAgger; all gates pass
  (0214); no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0049, ADR 0067, ADR 0085–0091,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-crossing-swap.md), experiments 0207–0214

## Context

0213 showed local DAgger retrained at any sensor range 20–100 solves the
task, but the range-60 policy transfers badly across masks (0.00 at range 20,
0.35 at 80/100). The next question is whether a single policy trained across
masks handles all ranges without per-range retraining.

## Decision

Add a range-augmented local BC/DAgger diagnostic on
`world.drone.crossing-swap.v1`:

- control: range-60 local policy (20 teacher + 2 × 20 episodes);
- augmented: 25 teacher + 2 × 25 episodes cycling masks `(20,40,60,80,100)`,
  with the DAgger student using the episode mask;
- same 11-feature local observation, shared per-drone MLP; fresh eval seeds
  150150–150169; evaluate control transfer, augmented BC, augmented DAgger on
  every mask; teacher/independent baselines;
- replay augmented DAgger at mask 60 on seed 150150;
- no change to canonical world/task/contracts; no canonical collision physics.

## Consequences

- Augmented DAgger: 1.00 task success / 0 violations / min sep 9.87–10.16 at
  every mask 20/40/60/80/100; 293.2–295.9 steps; scores match teacher ~10.433.
- Control transfer: range 20 0.00 / 1.00 violations / min sep 3.39; range 40
  0.95 / 0.05 violations / min sep 7.85; range 60 0.75; ranges 80/100 0.20 /
  0.00 / 1,256.8 steps.
- Augmented BC mean 0.17 success (0.05–0.30); DAgger remains necessary.
- All nine gates pass; 14,630 teacher / 97,516 final DAgger rows; 193.6 s;
  replay exact (mask 60, seed 150150, 306 actions, hash
  `93ab17c69ec8f012c30765428a3ca284ad9aadccffa2500734940140fd109ccc`).
- One geometry family/threshold; five masks; no benchmark freeze.

## Alternatives

- **Per-range retraining.** Already works (0213) but requires choosing and
  training a separate policy per mask; augmentation gives one policy.
- **Fixed range 60 with mask-transform trick.** Rejected: 0213 shows raw
  mismatch fails; training augmentation addresses it directly.
- **Canonical collision physics.** Still deferred: separate RFC/ADR needed.
- **Freeze a benchmark now.** Rejected: fixed masks/geometry, no
  expected-summary/runner surface.
