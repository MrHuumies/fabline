# Experiment 0163 — Per-crew observations with a one-report channel

- **Status:** preregistered
- **Date:** 2026-12-03
- **Type:** multi-agent / communication task audit
- **Task:** `factory.power.crew-shared-report.v1` (Phase 2c diagnostic; no frozen
  benchmark)
- **Code:** `src/fabline/env/crew_shared_report.py`,
  `src/fabline/harness/crew_shared_report.py`
- **CLI:** `python -m fabline crew-shared-report`
- **Benchmark:** no change; `factory-v0.6` remains frozen
- **Related:** RFC 0045, ADR 0065, experiments 0159–0162

## Question

Does a per-crew local view with a one-report-per-crew channel create a valid,
scripted-solvable communication task with a measurable cost against the
union-local and full-view oracles?

## Pilot (disclosed)

- 5 seeds ×5 episodes, radius 10.
- Report assigned 37.6 / 0.52; report greedy 53.6 / 0.68; local single
  26.8 / 0.28; union-local assigned 69.6 / 0.80; full-view assigned
  84.4 / 1.00; random 0.0.
- Communication cost vs union-local: 16.0; full-view gap vs report greedy:
  30.8. H1–H3 pass.

The formal block uses the same settings.

## Method

- Each crew sees only its own radius-10 target status/progress.
- Each crew reports one target per decision: nearest visible failed target, or
  nearest visible target if none failed.
- The dispatcher sees only reported targets (status/progress and map distances);
  unreported targets are unknown.
- Baselines: report assigned, report greedy, local single, random; union-local
  assigned and full-view assigned are oracles/comparators, not report baselines.
- Evaluation: seeds 110150–110154, 5 episodes each.
- No learned reporter in this audit.

## Gates

| Gate | Threshold |
|---|---|
| H1 report coordination | best report scripted ≥ single +10 |
| H2 report success | best report scripted success ≥0.60 |
| H3 communication cost | union-local assigned ≥ best report +10 |
| H4 full-view gap | full assigned ≥ best report +10 |
| H5 replay/hash | frozen world hash unchanged |
| H6 cost | seeds/episodes/radius reported |

## Freeze rule

- All gates pass: Phase 2c is a valid communication task; no automatic freeze.
- H1/H2 fail: report baselines are not solvable; do not add a learned reporter.
- H3 fails: the report channel is not constrained; report a control.
- H4 fails: full-view oracle is not informative; contract issue.
- H5/H6 fail: contract/reporting issue.
- Do not tune radius, report rule, seeds, or policies on test.

## Do not

- Freeze the task.
- Add a learned reporter in this experiment.
- Compare report scores to full-view scores without the oracle label.
