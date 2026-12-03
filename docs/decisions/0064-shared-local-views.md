# ADR 0064 — Local-view shared repair bay (Phase 2a)

- **Status:** accepted; Phase 2a implemented; 0159 audit positive; no benchmark
  freeze
- **Date:** 2026-12-03
- **Related:** RFC 0044, ADR 0062/0063, experiments 0149–0159,
  [task card](../tasks/crew-shared-local.md),
  [scope review](../coverage-review-shared-bay.md)
- **Predecessor:** Phase 1 full-observation shared bay

## Context

Phase 1 full observation is near its scripted ceiling: on 40 seeds, assigned
90.9/1.00 and learned movement 88.7/1.00. A benchmark freeze is blocked by the
missing partial-observation contract. Phase 2a adds a local view without
changing the action/reward/slot contracts.

## Decision

Add `factory.power.crew-shared-local.v1` as a task-layer Phase 2a diagnostic:

- radius 10; target status/progress visible only within the union of crew views;
- non-visible crew-target distances zeroed;
- local assigned/greedy/single/random baselines; full-view assigned as a
  privileged oracle;
- gates H1–H5 as in experiment 0159.

The audit is positive: local assigned **69.6 / 0.80**, local greedy 53.6 / 0.68,
single 26.8 / 0.28, full-view assigned 84.4 / 1.00, information gap **14.8**.
H1–H3 pass. Learned local movement (0160) is at parity: 69.6 / 0.80. Learned
local assignment (0161) is negative: 30.8 / 0.48. Shared report memory (0162) is
a control: ages 50–200 leave local assigned at 69.6 / 0.80. Phase 2c adds
per-crew observations with a one-report channel (0163): report greedy 53.6 / 0.68.

## Consequences

- Local views create a measurable information cost; the task is valid.
- A full-view oracle must not be reported as a local baseline.
- Learned local movement is at parity; learned local assignment collapses.
  Shared report memory is a control because Phase 2a already unions current
  views. Phase 2c is implemented (0163); a learned reporter
  and a graph/uncertainty-aware local assignment are deferred.
- Phase 1 remains diagnostic; `factory-v0.6` and the frozen ladder unchanged.
- A learned local policy or Phase 2b is a new pre-registration.

## Alternatives

- **Freeze Phase 1.** Rejected by ADR 0063.
- **Add report channel now.** Deferred: isolate local-view cost first.
- **Tune radius.** Rejected: radius 10 is the Phase 2a design choice.
