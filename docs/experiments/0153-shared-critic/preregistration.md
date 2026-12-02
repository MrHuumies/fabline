# Experiment 0153 — Centralized assignment critic on the shared bay

- **Status:** preregistered
- **Date:** 2026-12-02
- **Type:** multi-agent / centralized critic
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** `src/fabline/harness/crew_shared_critic.py`
- **CLI:** `python -m fabline crew-shared-critic`
- **Benchmark:** no change; `factory-v0.6` remains frozen; shared bay is not
  frozen
- **Related:** experiments 0149 (task audit), 0151 (assignment hybrid), 0152
  (factored-Q pilot)

## Question

Can a centralized rollout critic over initial three-crew target assignments
beat the 0151 pairwise-assignment hybrid and approach the scripted assigned
ceiling, without a full actor-critic?

## Pilot (disclosed)

- 27 valid training seeds, 60 assignments each, 1,620 rows.
- Critic features: reset observation, assignment one-hots, crew-target
  distances, failed flags.
- Labels: final score from a fixed-assignment scripted controller.
- Model: HistGradientBoostingRegressor, 200 iterations.
- Test: 67.6 / 1.00; assigned 84.4 / 1.00; 0151 hybrid 46.0 / 0.88; factored BC
  23.6 / 0.36; random 0.0.

The formal block uses 150 training seeds.

## Method

- Enumerate the 60 distinct initial 3-crew assignments over 5 targets.
- For each training seed, simulate every assignment with the fixed-assignment
  scripted controller: pursue the assigned target; when repaired, reassign to
  the nearest unassigned failed target; repairs clamped to one slot.
- Label each assignment with the final score.
- Features: reset observation + assignment one-hot + crew-target distances +
  failed flags.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0.
- Execution: choose the highest-predicted assignment at reset; run the
  fixed-assignment controller for the episode.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.
- Baselines: single, greedy, assigned, random (0149); factored BC 23.6 (0150);
  assignment hybrid 46.0 (0151).

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | assigned success ≥0.60 |
| H2 critic gap | critic ≥ random +10 |
| H3 critic success | critic success ≥0.60 |
| H4 beats assignment hybrid | critic ≥ 46.0 +10 |
| H5 approaches assigned | critic ≥ 0.75 × assigned score |
| H6 cost/replay | rows/seeds/seconds reported; frozen hash unchanged |

## Freeze rule

- All gates pass: positive centralized-critic result; no automatic benchmark
  freeze.
- H4 fails: report a partial result; the critic does not beat the assignment
  hybrid.
- H5 fails: report the gap to scripted control.
- H3 fails: negative learned baseline.
- H1/H6 fail: contract/reporting issue.
- Do not tune features, assignments, controller, or budget on test.

## Do not

- Claim this is end-to-end learned control.
- Freeze the shared-bay task.
- Retune 0149/0150/0151/0152.
