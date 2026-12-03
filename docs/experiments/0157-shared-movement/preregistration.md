# Experiment 0157 — Learned movement on the shared repair bay

- **Status:** preregistered
- **Date:** 2026-12-03
- **Type:** multi-agent / learned movement
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** `src/fabline/harness/crew_shared_movement.py`
- **CLI:** `python -m fabline crew-shared-movement`
- **Benchmark:** no change; `factory-v0.6` remains frozen; shared bay is not
  frozen
- **Related:** experiments 0149 (audit), 0151 (assignment), 0154 (slot critic),
  0155/0156 (combined pilots)

## Question

Can a terrain-aware learned movement policy replace the scripted BFS movement
while assignment and slot/repair remain scripted, closing most of the gap to the
assigned ceiling?

## Pilot (disclosed)

- 100 teacher episodes: 82.4 / 1.00.
- 300 teacher episodes: 80.8 / 1.00.
- Assigned 84.4 / 1.00; slot critic 75.6 / 1.00; assignment hybrid 46.0 / 0.88;
  factored BC 23.6 / 0.36.
- The 300-episode budget is used in the formal block.

## Method

- Teacher: `AssignedCrewPolicy`; assignment from `_assignment`.
- Features: 35-feature state + assigned-target one-hot (5) + crew one-hot (3) +
  7×7 walkability window (49) + relative target endpoint (2).
- Labels: teacher move/wait action for non-repair rows (5 classes); repair rows
  are excluded because repair is scripted.
- Model: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Execution: scripted assignment; first adjacent crew with the slot repairs;
  other crews use the learned move/wait action over legal moves; wait fallback
  if the joint action is masked.
- Training: 300 teacher episodes, seeds 31000–31299.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.
- Baselines: single, greedy, assigned, random; references 0154 slot critic
  75.6, 0151 assignment 46.0, 0150 factored BC 23.6.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | assigned success ≥0.60 |
| H2 learned gap | movement ≥ random +10 |
| H3 learned success | movement success ≥0.60 |
| H4 beats slot critic | movement ≥ 75.6 |
| H5 approaches assigned | movement ≥ 0.95 × assigned score |
| H6 cost/replay | rows/episodes/seconds reported; frozen hash unchanged |

## Freeze rule

- All gates pass: positive movement hybrid; no automatic benchmark freeze.
- H4 fails: movement does not beat the slot-routing hybrid; report.
- H5 fails: report the gap to scripted control.
- H3 fails: negative learned movement.
- H1/H6 fail: contract/reporting issue.
- Do not tune features, terrain radius, repair ordering, or budget on test.

## Do not

- Claim this is fully end-to-end; assignment and repair are scripted.
- Freeze the shared-bay task.
- Retune 0149/0151/0154/0155/0156.
