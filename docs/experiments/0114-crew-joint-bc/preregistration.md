# Experiment 0114 — Centralized joint-action BC on sequential crews

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** multi-agent / imitation follow-up
- **Task:** `factory.power.crew-sequential.v1` (frozen `factory-v0.6` challenge)
- **Code:** `src/fabline/harness/crew_joint_bc.py`
- **CLI:** `python -m fabline crew-joint-bc`
- **Benchmark:** no change; `factory-v0.6` remains frozen
- **Related:** experiments 0093, 0094, 0095, 0096

## Question

Can a centralized joint-action behavior-cloning policy close the `factory-v0.6`
challenge gates H3/H4? The frozen task has two crews, five targets, 36 joint
actions, and shared 20-feature observations. The frozen BC baseline scores
9.2/0.20; the scripted assigned policy scores 33.6/1.00.

## Hypotheses

- A centralized joint-action MLP imitates the assigned teacher better than the
  frozen per-crew BC and tabular Q.
- The learned policy reaches at least random +10 score and 0.60 success.
- If it fails, the joint-BC line is closed at this budget; a new
  architecture/representation is a new pre-registration.

## Method

- Teacher: deterministic `AssignedCrewPolicy`.
- Training: 300 teacher episodes from seeds 31000–31299 (skipping invalid
  layouts).
- Features: the frozen 20-feature shared observation.
- Labels: joint action index (36 classes).
- Model: MLP 128×128, 300 iterations, random_state 0.
- Evaluation: frozen test seeds 110150–110154, 5 episodes per seed.
- Baselines: single crew, greedy, assigned, random.

## Pilot

The exploratory pilot used different training seeds and a smaller test block:

- GBDT 150 teacher + 2 DAgger rounds: 6.0 / 0.20.
- MLP 300 teacher: 4.0 / 0.40.
- Assigned teacher: 34.0 / 1.00; random 0.0 / 0.00.

The pilot is negative. The formal block uses fresh training seeds and the
frozen test seeds.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | assigned success ≥0.60 |
| H2 learned gap | joint BC ≥ random +10 |
| H3 learned success | joint BC success ≥0.60 |
| H4 cost reported | model rows/episodes/seconds reported |

## Freeze rule

- All gates pass: report a positive multi-agent follow-up; do not change the
  frozen benchmark without a new version.
- H1 passes but H2/H3 fail: report a negative boundary and close the joint-BC
  line at this budget. Do not tune the teacher, features, model, budget, or
  seeds.
- H1 fails: the task setup is invalid for this experiment; report it.

## Analysis

- Report score, 95% CI, success, repairs, and cost for every policy.
- Report the learned gap and the frozen BC/Q reference.
- Negative results go first.
- This is a method experiment, not a new benchmark task.
