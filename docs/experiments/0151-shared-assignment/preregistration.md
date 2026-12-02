# Experiment 0151 — Learned assignment with scripted slot control

- **Status:** preregistered
- **Date:** 2026-12-02
- **Type:** multi-agent / learned coordination baseline
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** `src/fabline/harness/crew_shared_assignment.py`
- **CLI:** `python -m fabline crew-shared-assignment`
- **Benchmark:** no change; `factory-v0.6` remains frozen; shared bay is not
  frozen
- **Related:** experiments 0142 (2-crew assignment hybrid), 0149 (task audit),
  0150 (factored BC negative)

## Question

Can a learned target-assignment layer, with scripted movement/repair and the
shared-slot clamp, produce the first positive learned baseline on the shared
repair bay? This is a hybrid: movement and repair are scripted; only the
crew→target assignment is learned.

## Pilot (disclosed)

- 100 teacher episodes: 64.8 / 0.88.
- 300 teacher episodes: 46.0 / 0.88.
- Assigned teacher: 84.4 / 1.00; single crew 26.8 / 0.28; factored BC 23.6 /
  0.36; random 0.0.
- The 300-episode budget is used in the formal block to avoid selecting the
  higher-scoring 100-episode pilot.

## Method

- Teacher: `AssignedCrewPolicy`; labels from its distinct assignment.
- Training: 300 teacher episodes, seeds 31000–31299; 138,917 pair rows.
- Pair features: 35-feature shared observation + crew one-hot (3) + target
  one-hot (5).
- Labels: 1 for the teacher's assigned target for that crew, else 0.
- Model: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Decoder: enumerate failed-target assignments (or None) and choose the
  distinct assignment maximizing summed probability; duplicates are allowed only
  when one target remains.
- Control: scripted `_pursue` BFS movement/repair; repairs clamped to one slot;
  wait fallback if the joint action is masked.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.
- Baselines: single, greedy, assigned, random, factored BC from 0149/0150.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | assigned success ≥0.60 |
| H2 learned gap | assignment hybrid ≥ random +10 |
| H3 learned success | assignment hybrid success ≥0.60 |
| H4 beats single crew | assignment hybrid ≥ single crew +10 |
| H5 beats factored BC | assignment hybrid ≥ factored BC +10 |
| H6 cost/replay | rows/episodes/seconds reported; frozen hash unchanged |

## Freeze rule

- All gates pass: report a positive hybrid learned baseline; no automatic
  benchmark freeze.
- H3/H4 fail: report a negative/partial boundary and close the assignment
  hybrid at this budget.
- H5 fails but H3/H4 pass: the hybrid helps but does not separate from factored
  BC; report mixed.
- H1/H6 fail: contract/reporting issue.
- Do not tune features, decoder, budget, or thresholds on test.

## Do not

- Claim this is end-to-end learned control.
- Freeze the shared-bay task.
- Retune 0149/0150.
