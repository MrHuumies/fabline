# Experiment 0160 — Learned local movement on the shared bay

- **Status:** preregistered
- **Date:** 2026-12-03
- **Type:** multi-agent / learned local policy
- **Task:** `factory.power.crew-shared-local.v1` (Phase 2a diagnostic)
- **Code:** `src/fabline/harness/crew_shared_local_movement.py`
- **CLI:** `python -m fabline crew-shared-local-movement`
- **Benchmark:** no change; `factory-v0.6` remains frozen; local bay is not
  frozen
- **Related:** experiments 0157 (full-view movement), 0159 (local-view audit)

## Question

Can a terrain-aware learned movement policy trained on Phase 2a local views
match or beat the local assigned baseline while assignment and slot repair stay
scripted, and how much of the 14.8-point full-view information gap remains?

## Pilot (disclosed)

- 100 teacher episodes: 76.8 / 0.88.
- 300 teacher episodes: 69.6 / 0.80.
- Local assigned 69.6 / 0.80; local greedy 53.6 / 0.68; local single 26.8 /
  0.28; full-view assigned 84.4 / 1.00.
- The 300-episode budget is used in the formal block.

## Method

- Environment: Phase 2a local view, radius 10; same actions/reward/slot.
- Assignment: local assigned rule over known failed targets; explore unknown
  targets when none are known.
- Features: local 35-feature observation + assigned-target one-hot (5) + crew
  one-hot (3) + 7×7 walkability (49) + relative target endpoint (2).
- Labels: teacher move/wait actions for non-repair rows; repair is scripted.
- Model: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Training: 300 local teacher episodes, seeds 31000–31299.
- Execution: local assignment; first adjacent crew with the slot repairs; other
  crews use learned move/wait; wait fallback if masked.
- Evaluation: seeds 110150–110154, 5 episodes each.
- Baselines: local assigned, local greedy, local single, random; full-view
  assigned oracle (privileged).

## Gates

| Gate | Threshold |
|---|---|
| H1 local teacher success | local assigned success ≥0.60 |
| H2 learned gap | local movement ≥ random +10 |
| H3 learned success | local movement success ≥0.60 |
| H4 beats local greedy | local movement ≥ local greedy +10 |
| H5 near local assigned | local movement ≥ 0.95 × local assigned |
| H6 cost/replay | rows/episodes/seconds reported; frozen hash unchanged |

## Freeze rule

- All gates pass: positive learned local movement baseline; no automatic
  benchmark freeze.
- H4 fails: learned local movement does not beat local greedy.
- H5 fails: movement regresses from local assigned; report.
- H3 fails: negative learned local policy.
- H1/H6 fail: contract/reporting issue.
- Do not tune features, radius, repair order, or budget on test.

## Do not

- Claim the local information gap is closed.
- Freeze the local task.
- Retune 0157/0159.
