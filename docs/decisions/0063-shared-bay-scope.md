# ADR 0063 — Shared-bay scope review: no Phase 1 freeze

- **Status:** accepted; Phase 1 remains diagnostic; no benchmark freeze
- **Date:** 2026-12-03
- **Related:** RFC 0043, ADR 0062, experiments 0148–0156,
  [scope review](../coverage-review-shared-bay.md),
  [task card](../tasks/crew-shared-sequential.md)
- **Predecessor:** `factory-v0.6` remains the frozen two-crew challenge;
  `factory-v0.19` remains the current benchmark

## Context

The three-crew shared repair bay is valid and resource-sensitive: assigned
84.4/1.00, greedy 70.4/1.00, single 26.8/0.28, 3-slot ceiling 126.8, slot gap
42.4 (0149). Learned baselines are mixed:

- factored BC 23.6/0.36 (0150);
- assignment hybrid 46.0/0.88 (0151);
- one-shot assignment critic 37.6/0.84 (0153);
- per-step slot critic 75.6/1.00 (0154);
- combined 64.8/0.68 and co-trained 62.4/0.80 (0155/0156);
- learned movement 80.8/1.00 (0157);
- 40-seed block: assigned 90.9/1.00, movement 88.7/1.00, slot critic 87.25/1.00,
  slot gap 25.15 (0158);
- Phase 2a local views: local assigned 69.6/0.80 vs full oracle 84.4/1.00,
  information gap 14.8 (0159).

The 40-seed block is stable and all seven gates pass. The best learned result is
a movement hybrid with scripted assignment and slot choice, 2.2 below assigned on
that block.
Phase 2 local views are unimplemented, and no benchmark runner/expected summary
exists.

## Decision

Do **not** freeze Phase 1 as a benchmark. Keep
`factory.power.crew-shared-sequential.v1` as a diagnostic until:

1. a proper joint actor-critic or learned-movement baseline is tested, or
2. Phase 2 local views/report are scoped, or
3. a 40-seed stability block and expected-summary contract are built.

Any future freeze requires a separate explicit owner approval and a new ADR.

## Consequences

- The frozen ladder stays at `factory-v0.19`; `factory-v0.6` is unchanged.
- The shared bay remains available for method work and is not a public benchmark.
- The best learned result (movement 88.7/1.00 on 40 seeds) is recorded as a
  hybrid boundary, not a standard.
- The 40-seed block passes and Phase 2a local views are valid; a learned local
  policy, Phase 2b report channel, and the expected-summary surface are still
  missing.
- A future freeze must decide standard vs challenge and may require a new
  observation contract.

## Alternatives

- **Freeze now as a challenge.** Rejected: best learned is hybrid; Phase 2 and
  expected summary are missing.
- **Freeze now as standard.** Rejected: no end-to-end learned baseline.
- **Drop the task.** Rejected: it is valid and resource-sensitive; keep it
  diagnostic.
- **Raise the seed block without a freeze.** Allowed as a future audit.

## Follow-ups

- [ ] Joint actor-critic or learned movement on Phase 1.
- [ ] Phase 2 local views/report, if scoped.
- [ ] 40-seed stability block and expected-summary builder if a freeze is
  requested.
