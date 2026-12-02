# Experiment 0150 — Factored per-crew BC on the shared repair bay

- **Status:** preregistered
- **Date:** 2026-12-02
- **Type:** multi-agent / imitation baseline
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** `src/fabline/harness/crew_shared_bc.py`
- **CLI:** `python -m fabline crew-shared-bc`
- **Benchmark:** no change; `factory-v0.6` remains frozen; shared bay is not
  frozen
- **Related:** experiments 0114 (joint BC negative), 0149 (task audit)

## Question

Can a factored per-crew BC policy coordinate the single shared repair slot,
where the 216-way joint classifier failed on `factory-v0.6`? One shared
6-action classifier is conditioned on a crew one-hot; repair actions are
clamped to one slot at execution.

## Pilot (disclosed)

- 100 teacher episodes: 25.2 / 0.40.
- 300 teacher episodes: 23.6 / 0.36.
- 300 + 2 DAgger rounds: 11.2 / 0.20 (worse; not used in the formal block).
- Assigned teacher: 84.4 / 1.00; single crew 26.8 / 0.28; random 0.0.
- The pilot fails the success and single-crew gates.

The formal block below is fixed before the post-registration run.

## Method

- Teacher: `AssignedCrewPolicy` on the shared-bay task.
- Training: 300 teacher episodes, seeds 31000–31299; each step contributes
  three rows (one per crew).
- Features: 35-feature shared observation + 3-way crew one-hot.
- Labels: per-crew action (6 classes).
- Model: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Execution: per-crew argmax over legal actions; clamp repairs to one slot;
  fall back to wait if the joint action is still masked.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.
- Baselines: single, greedy, assigned, random from 0149.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | assigned success ≥0.60 |
| H2 learned gap | factored BC ≥ random +10 |
| H3 learned success | factored BC success ≥0.60 |
| H4 beats single crew | factored BC score ≥ single crew score |
| H5 cost reported | rows/episodes/seconds reported |
| H6 replay/hash | frozen world hash unchanged |

## Freeze rule

- All gates pass: positive learned baseline; no automatic benchmark freeze.
- H3 or H4 fails: report a negative boundary and close factored BC at this
  budget. A CTDE/graph policy or more data is a new pre-registration.
- H1/H5/H6 fail: contract or reporting issue.
- Do not tune features, model, DAgger, or budget on test.

## Do not

- Use DAgger in the formal block; the pilot is negative.
- Lower H3/H4.
- Freeze the task.
- Retune 0149.
