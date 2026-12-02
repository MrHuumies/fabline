# Experiment 0149 — Sequential three-crew shared repair bay

- **Status:** preregistered
- **Date:** 2026-12-02
- **Type:** multi-agent / shared-resource task audit
- **Task:** `factory.power.crew-shared-sequential.v1` (new diagnostic; no frozen
  benchmark)
- **Code:** `src/fabline/env/crew_shared_sequential.py`,
  `src/fabline/harness/crew_shared_sequential.py`
- **CLI:** `python -m fabline crew-shared-sequential`
- **Benchmark:** no change; `factory-v0.6` remains frozen
- **Related:** RFC 0043, ADR 0062, experiments 0142/0143/0148

## Question

Does a sequential three-crew task with one shared repair slot create a valid,
solvable, and resource-sensitive task, unlike the one-shot shared-kit pilot?

## Pilot (disclosed)

- 32×32 gear layout, 600 ticks, 5 targets, 1 slot.
- Seeds 110150–110154, 5 episodes each.
- Assigned 84.4 / 1.00; greedy 70.4 / 1.00; single 26.8 / 0.28; random 0.0.
- 3-slot assigned 126.8 / 1.00; slot gap +42.4.
- The pilot passes H1–H5.

The formal block below is fixed before the post-registration run.

## Method

- Task as in the task card: 3 crews, 5 targets, 600 ticks, 1 slot.
- Baselines: noop, single, greedy, assigned, random.
- Resource diagnostic: the best scripted policy with 3 slots.
- Evaluation: 5 seeds, 5 episodes each; frozen world hash.
- No learned policy in this audit.

## Gates

| Gate | Threshold |
|---|---|
| H1 coordination | best scripted ≥ single +10 |
| H2 scripted success | best scripted success ≥0.60 |
| H3 slot pressure | 3-slot best scripted ≥ 1-slot best scripted +10 |
| H4 replay | frozen world hash unchanged |
| H5 cost | seeds/episodes/slot settings reported |

## Freeze rule

- All gates pass: task is valid; no automatic benchmark freeze.
- H1/H2 fail: task is not valid; do not add a learned baseline.
- H3 fails: report a control and do not promote the shared-resource mechanic.
- H4/H5 fail: contract/reporting issue.
- Do not tune ticks, targets, slots, or seeds on test.

## Do not

- Freeze the task.
- Compare its score directly to `factory-v0.6`.
- Add local views/communication in this experiment.
- Tune the one-slot constraint to make a learned method win.
