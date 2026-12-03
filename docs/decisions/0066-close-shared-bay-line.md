# ADR 0066 — Close the shared-bay method line as diagnostic

- **Status:** accepted; shared-bay method line closed; no benchmark freeze
- **Date:** 2026-12-03
- **Related:** ADR 0062/0063/0064/0065, experiments 0148–0164,
  [scope review](../coverage-review-shared-bay.md),
  [task cards](../tasks/crew-shared-sequential.md)
- **Predecessor:** `factory-v0.6` remains the frozen two-crew challenge;
  `factory-v0.19` remains the current benchmark

## Context

The shared-bay line has produced:

- a valid Phase 1 task with a stable 40-seed block (assigned 90.9/1.00,
  movement 88.7/1.00, slot gap 25.15);
- a valid Phase 2a local-view task (local assigned 69.6/0.80 vs full 84.4/1.00);
- a valid Phase 2c per-crew report channel (report greedy 53.6/0.68 vs union
  69.6/0.80);
- positive assignment, slot, and movement heads, but only as hybrids with
  scripted layers;
- negative factored BC, local assignment, report memory, and learned reporter;
- no fully end-to-end policy and no expected-summary/runner surface.

More head combinations would be tuning, not a new coverage axis. A freeze would
encode a hybrid best result and a partial observation contract.

## Decision

Close the shared-bay method line as a **diagnostic**. Do not freeze a Phase 1/2a/
2c benchmark. Do not run further head-combination variants on the recorded
budgets.

The tasks, RFCs, ADRs, experiments, and results remain in the repo for
provenance. A future freeze or new method requires a separate scope decision and
explicit owner approval.

## Consequences

- Frozen ladder stays at `factory-v0.19`; `factory-v0.6` is unchanged.
- The shared bay is not a public benchmark.
- The best learned result (Phase 1 movement 88.7/1.00 on 40 seeds) is a hybrid
  boundary, not a standard.
- A future step is either a **new game/content mechanic** or a **proper
  actor-critic at a much larger budget** with a new pre-registration; neither is
  approved by this ADR.
- Package 0.20.0 and benchmark `factory-v0.19` are unchanged.

## Alternatives

- **Freeze Phase 1 as a challenge/standard.** Rejected: best learned is hybrid,
  Phase 2c reporter is negative, expected-summary surface missing.
- **Keep adding head variants.** Rejected: tuning without a new coverage axis.
- **Delete the diagnostic tasks.** Rejected: valid provenance and reusable
  baselines.
- **Retune 0150–0164.** Rejected by the no-tuning rule.
