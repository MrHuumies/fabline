# Experiment 0159 — Local-view shared repair bay (Phase 2a)

- **Status:** preregistered
- **Date:** 2026-12-03
- **Type:** multi-agent / partial-observation task audit
- **Task:** `factory.power.crew-shared-local.v1` (new diagnostic; no frozen
  benchmark)
- **Code:** `src/fabline/env/crew_shared_local.py`,
  `src/fabline/harness/crew_shared_local.py`
- **CLI:** `python -m fabline crew-shared-local`
- **Benchmark:** no change; `factory-v0.6` remains frozen
- **Related:** RFC 0044, ADR 0064, experiments 0149/0154/0157/0158

## Question

Does a radius-10 local view of target status/progress create a valid,
scripted-solvable partial-observation task with a measurable information cost
against the full-view assigned oracle?

## Pilot (disclosed)

- 5 seeds ×5 episodes, radius 10.
- Local assigned 69.6 / 0.80; local greedy 53.6 / 0.68; single 26.8 / 0.28;
  full-view assigned 84.4 / 1.00; random 0.0.
- Information gap 14.8; H1–H3 pass.

The formal block uses the same settings.

## Method

- Same shared-bay actions, reward, 3 crews, 5 targets, 600 ticks, 1 slot.
- Local observation: a target's failed/progress state is visible only if a crew
  is within radius 10; distances from a crew that cannot see the target are
  zero. Actions/reward are unchanged.
- Local baselines: local assigned, local greedy, local single, random.
- Full-view assigned is a privileged oracle, not a local baseline.
- Evaluation: seeds 110150–110154, 5 episodes each.
- No learned local policy in this audit.

## Gates

| Gate | Threshold |
|---|---|
| H1 local coordination | local assigned ≥ single +10 |
| H2 local success | local assigned success ≥0.60 |
| H3 information cost | full assigned ≥ local assigned +10 |
| H4 replay/hash | frozen world hash unchanged |
| H5 cost | seeds/episodes/radius reported |

## Freeze rule

- All gates pass: Phase 2a is a valid local-view task; no automatic freeze.
- H1/H2 fail: local baselines are not solvable; do not add learning.
- H3 fails: local views do not create an information cost; report a control.
- H4/H5 fail: contract/reporting issue.
- Do not tune radius, seeds, or local policies on test.

## Do not

- Freeze the task.
- Add a report channel or learned local policy in this experiment.
- Compare local scores to full-view scores without the oracle label.
