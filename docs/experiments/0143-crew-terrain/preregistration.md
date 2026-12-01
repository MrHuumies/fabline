# Experiment 0143 — Terrain-aware end-to-end sequential crews

- **Status:** preregistered
- **Date:** 2026-12-02
- **Type:** multi-agent / partial-view representation
- **Task:** `factory.power.crew-terrain.v1` (new diagnostic variant; no frozen benchmark)
- **Code:** `src/fabline/harness/crew_terrain.py`
- **CLI:** `python -m fabline crew-terrain`
- **Benchmark:** no change; `factory-v0.6` remains frozen
- **Related:** experiments 0114 (joint BC negative), 0142 (assignment hybrid positive but partial)

## Question

The frozen sequential-crew observation has no terrain. A learned movement
controller therefore cannot reproduce the scripted BFS pathfinder. Does adding a
local walkability window and a relative target endpoint make **learned
assignment + learned movement** viable, without scripted control at execution?

## Pilot (disclosed)

- 100 teacher episodes, frozen 28-feature observation: end-to-end 6.0 / 0.04.
- 100 teacher episodes, local 7×7 terrain: 14.8 / 0.52.
- 300 teacher episodes, local 7×7 terrain, 200/200 iterations: 27.2 / 0.68.
- Scripted assigned reference: 33.6 / 1.00.
The pilot chose the terrain radius, 300-episode budget, and 200/200 iterations.
The formal block below is fixed before the post-registration run.

## Method

- Task variant: same actions, reward, episode, and target layout as
  `factory.power.crew-sequential.v1`.
- Observation for the movement model: the 28-feature shared state + crew
  one-hot + assigned-target one-hot + a 7×7 walkability window around the crew
  (radius 3) + relative target endpoint (dx, dy).
- Assignment model: pairwise target scorer on the 28-feature state + crew/target
  one-hots; distinct-assignment decoder.
- Movement model: 6-action classifier on the terrain features; legal-action mask
  at execution.
- Both models: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Training: 300 teacher episodes from seeds 31000–31299, 93,072 pair rows and
  25,920 movement rows.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.
- Baselines: single crew, greedy, assigned, random, frozen per-crew BC. The
  frozen-observation end-to-end policy is a comparison, not the terrain task's
  primary policy.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | assigned success ≥0.60 |
| H2 frozen end-to-end gap | frozen score ≥ random +10 |
| H3 frozen end-to-end success | frozen success ≥0.60 |
| H4 terrain end-to-end gap | terrain score ≥ random +10 |
| H5 terrain end-to-end success | terrain success ≥0.60 |
| H6 terrain beats frozen | terrain score ≥ frozen +10 |
| H7 cost reported | rows, episodes, seconds reported |

`terrain_positive` requires H1, H4, H5, H6, H7. H2/H3 are the
frozen-observation boundary and are expected to fail.

## Freeze rule

- Terrain gates pass: report a positive terrain-aware end-to-end result; do not
  freeze a benchmark. The task remains a diagnostic variant.
- H4/H5 fail: report a negative terrain result and close the local-terrain line.
- H6 fails but H4/H5 pass: report mixed; terrain helps but not enough to separate
  from the frozen representation.
- H1/H7 fail: contract or reporting issue.
- Do not tune grid radius, features, model, budget, seeds, or thresholds on test.

## Do not

- Claim this solves the frozen 28-feature sequential-crew challenge.
- Present the terrain variant as a frozen benchmark.
- Retune 0114 or 0142.
- Lower a gate after seeing the formal result.
