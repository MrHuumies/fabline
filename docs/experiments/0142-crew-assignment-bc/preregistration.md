# Experiment 0142 — Learned assignment with scripted control on sequential crews

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** multi-agent / representation follow-up
- **Task:** `factory.power.crew-sequential.v1` (frozen `factory-v0.6` challenge)
- **Code:** `src/fabline/harness/crew_assignment_bc.py`
- **CLI:** `python -m fabline crew-assignment-bc`
- **Benchmark:** no change; `factory-v0.6` remains frozen
- **Related:** experiments 0114 (joint BC negative), 0093–0096

## Question

After centralized joint-action BC collapsed (0114: 0.0 / 0.04), is the barrier
the **assignment/coordination layer** or low-level movement control? This
experiment learns only the target assignment and keeps the scripted
`_pursue` movement/repair controller. It is a decomposition test, not an
end-to-end policy.

## Method

- Teacher: deterministic `AssignedCrewPolicy`.
- Training: 300 teacher episodes from seeds 31000–31299 (skipping invalid
  layouts), matching the 0114 training block.
- Pair features: the 28-feature shared observation + crew one-hot (2) + target
  one-hot (5).
- Labels: for each failed target, 1 if it is the teacher's assigned target for
  that crew, else 0.
- Model: `HistGradientBoostingClassifier(max_iter=200, random_state=0)`.
- Decoder: score all failed (crew, target) pairs; choose a distinct ordered pair
  maximizing the summed probability; if one target remains, both crews pursue
  it.
- Control: `_pursue` (scripted BFS movement and repair); fall back to wait if the
  selected action is masked.
- Evaluation: frozen seeds 110150–110154, 5 episodes per seed (25 episodes).
- Baselines: single crew, greedy, assigned, random, and the frozen per-crew BC
  (50 episodes, seed 20000). The 0114 joint BC result (0.0 / 0.04) is cited.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | assigned success ≥0.60 |
| H2 learned gap | assignment BC score ≥ random +10 |
| H3 learned success | assignment BC success ≥0.60 |
| H4 beats frozen BC | assignment BC score ≥ per-crew BC +10 |
| H5 cost reported | rows, episodes, seconds reported |

## Freeze rule

- All gates pass: report a positive **hybrid** result; assignment is learnable
  with scripted control. Do not freeze a benchmark; end-to-end control remains
  a challenge.
- H2/H3 fail: report a negative boundary and close the assignment-hybrid line.
- H4 fails but H2/H3 pass: report mixed; the learned assignment helps but does
  not beat the existing per-crew BC.
- H1/H5 fail: contract or reporting issue; fix only the broken part.
- Do not tune features, model, decoder, episodes, or thresholds on test.

## Do not

- Claim this solves the end-to-end sequential-crew challenge.
- Change the frozen task, seeds, or teacher.
- Retune 0114 or the frozen BC baseline.
- Freeze a benchmark.
