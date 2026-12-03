# Experiment 0161 — Learned local assignment on the shared bay

- **Status:** preregistered
- **Date:** 2026-12-03
- **Type:** multi-agent / learned local assignment
- **Task:** `factory.power.crew-shared-local.v1` (Phase 2a diagnostic)
- **Code:** `src/fabline/harness/crew_shared_local_assignment.py`
- **CLI:** `python -m fabline crew-shared-local-assignment`
- **Benchmark:** no change; `factory-v0.6` remains frozen; local bay is not
  frozen
- **Related:** experiments 0159 (local audit), 0160 (local movement)

## Question

Can a pairwise crew→target assignment classifier trained on local observations
match the local assigned baseline while movement and slot repair stay scripted?

## Pilot (disclosed)

- 100 teacher episodes: 32.8 / 0.52.
- 300 teacher episodes: 30.8 / 0.48.
- Local assigned 69.6 / 0.80; local greedy 53.6 / 0.68; local movement 69.6 /
  0.80; full-view assigned 84.4 / 1.00.
- The 300-episode budget is used in the formal block.

## Method

- Environment: Phase 2a local view, radius 10.
- Pair features: local 35-feature observation + crew one-hot (3) + target
  one-hot (5).
- Labels: local assigned rule over known failed targets; unknown-target
  exploration rows are not labeled.
- Model: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Training: 300 local teacher episodes, seeds 31000–31299; 102,995 rows.
- Decoder: choose a distinct known-failed-target assignment maximizing summed
  probability; fall back to local unknown-target exploration when none are
  known.
- Movement/repair: scripted local `_pursue` and slot clamp.
- Evaluation: seeds 110150–110154, 5 episodes each.
- Baselines: local assigned, local greedy, local single, local movement, random;
  full-view assigned oracle (privileged).

## Gates

| Gate | Threshold |
|---|---|
| H1 local teacher success | local assigned success ≥0.60 |
| H2 learned gap | local assignment ≥ random +10 |
| H3 learned success | local assignment success ≥0.60 |
| H4 beats local greedy | local assignment ≥ local greedy +10 |
| H5 near local assigned | local assignment ≥ 0.95 × local assigned |
| H6 cost/replay | rows/episodes/seconds reported; frozen hash unchanged |

## Freeze rule

- All gates pass: positive learned local assignment baseline; no automatic
  freeze.
- H3/H4/H5 fail: negative/partial; close the local assignment line at this
  representation.
- H1/H6 fail: contract/reporting issue.
- Do not tune features, decoder, exploration, or budget on test.

## Do not

- Claim the local information gap is closed.
- Freeze the local task.
- Retune 0159/0160.
