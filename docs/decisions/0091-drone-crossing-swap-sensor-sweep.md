# ADR 0091 — Sweep local sensor range and audit transfer

- **Status:** accepted; positive sensor-range/transfer boundary diagnostic; all
  gates pass (0213); no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0049, ADR 0067, ADR 0085–0090,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-crossing-swap.md), experiments 0207–0213

## Context

0211 introduced a local observation masked outside sensor range 60, and 0212
showed it generalizes across geometry shifts. How sensitive is it to the
visibility range itself? Can retraining at other ranges solve the task, and
does a range-60 policy transfer to different evaluation masks?

## Decision

Add a local sensor-range sweep and transfer diagnostic on
`world.drone.crossing-swap.v1`:

- sensor ranges `20, 40, 60, 80, 100`; transfer source range 60;
- local 11-feature observation; only other-drone visibility mask radius
  changes;
- per range: train local BC and DAgger on default geometry from 20 teacher +
  2 × 20 DAgger episodes (seeds 31000 / 32000 / 33000);
- evaluate retrained local BC/Dagger at that range and transfer the range-60
  local Dagger at every eval range on fresh seeds 140150–140169;
- teacher and independent baselines; replay range-60 local DAgger seed 140150;
- no change to canonical world/task/contracts; no canonical collision physics.

## Consequences

- Retrained local DAgger: 1.00 at ranges 20/40/80/100, 0.95 at 60; all 0
  violations, min separation 9.67–10.07, steps 300.8–359.8.
- Retrained local BC mean 0.21 success (0.10–0.50).
- Transfer from range 60: range 20 0.00 success / 1.00 violations / min sep
  3.49; range 40 0.90 / 0.10 violations / min sep 7.92; range 60 0.95 / 0.00;
  ranges 80 and 100 0.35 / 0.00 / min sep 9.18 / 1,080.8 steps.
- Teacher 1.00 / 0.00 every range; independent 0.00 / 1.00.
- All eight gates pass; 278.9 s; replay exact (seed 140150, 292 actions, hash
  `268cbef2c96d16133d5c1622631aae509eb40c00bbb08f25a4459d294d4c2d8e`).
- Sensor range is part of the observation contract, not canonical state; no
  benchmark freeze.

## Alternatives

- **Train one policy with randomized sensor masks.** Deferred: this sweep
  first establishes that range mismatch is a real failure mode; range
  augmentation is a follow-up method slice.
- **Report only awareness at fixed ranges.** Rejected: the mask-transfer
  failure is the key finding.
- **Canonical collision physics.** Still deferred: separate RFC/ADR needed.
- **Freeze a benchmark now.** Rejected: fixed geometry/range grid, no
  expected-summary/runner surface.
