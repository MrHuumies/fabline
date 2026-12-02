# Experiment 0151 — Learned assignment with scripted slot control

- **Status:** complete (positive hybrid learned baseline; partial; no benchmark
  freeze)
- **Date:** 2026-12-02
- **Type:** multi-agent / learned coordination baseline
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** `src/fabline/harness/crew_shared_assignment.py`
- **CLI:** `python -m fabline crew-shared-assignment`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen; shared bay is not
  frozen
- **Related:** experiments 0142 (2-crew assignment hybrid), 0149 (task audit),
  0150 (factored BC negative)

## Result in one paragraph

**A learned assignment layer gives the first positive learned baseline on the
shared repair bay.** It scores **46.0 / 0.88**, versus single crew **26.8 /
0.28**, factored BC **23.6 / 0.36**, random **0.0**, and assigned **84.4 /
1.00**. All six gates pass. Movement, repair, and the slot clamp are scripted;
only the crew→target assignment is learned. The hybrid is **38.4 points below**
the scripted assigned ceiling and succeeds on 0.88 of episodes, so it is a
partial result. **No benchmark freeze.**

## Method

- Teacher: `AssignedCrewPolicy`; labels from its distinct assignment.
- Training: 300 teacher episodes, seeds 31000–31299; 138,917 pair rows.
- Pair features: 35-feature shared observation + crew one-hot (3) + target
  one-hot (5).
- Model: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Decoder: choose a distinct failed-target assignment maximizing summed
  probability; duplicates allowed only when one target remains.
- Control: scripted `_pursue` BFS movement/repair; repairs clamped to one slot;
  wait fallback if masked.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.

## Formal results

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| assigned | **84.4** | **1.00** | 5.0 |
| greedy | 70.4 | 1.00 | 5.0 |
| **assignment BC** | **46.0** | **0.88** | 4.8 |
| single crew | 26.8 | 0.28 | 3.6 |
| factored BC (0150) | 23.6 | 0.36 | 3.6 |
| random | 0.0 | 0.00 | 0.04 |

## Gates

| Gate | Result |
|---|---|
| H1 teacher success | **pass**, 1.00 |
| H2 learned gap | **pass**, +46.0 over random |
| H3 learned success | **pass**, 0.88 ≥ 0.60 |
| H4 beats single crew | **pass**, 46.0 ≥ 36.8 |
| H5 beats factored BC | **pass**, 46.0 ≥ 33.6 |
| H6 cost/replay | pass, 138,917 rows / 300 episodes |

`positive = true`; no benchmark freeze.

## Interpretation

- **Assignment is learnable; low-level control is still scripted.** The hybrid
  succeeds where factored BC fails, supporting the coordination-layer reading.
- **The gap to assigned remains large.** 46.0 vs 84.4; learned assignment
  errors and slot timing still cost 38.4 points.
- **The 100-episode pilot scored higher (64.8 / 0.88).** The formal 300-episode
  budget is lower but was pre-registered to avoid selecting the better pilot.
- **Not end-to-end.** Movement and repair are scripted; a CTDE/graph policy or
  learned movement remains open.
- **No benchmark change.** The shared bay is not frozen; `factory-v0.6` is
  unchanged.

## Next

1. Do not tune features, decoder, budget, or thresholds on test.
2. A CTDE/graph policy or learned movement is the next pre-registration.
3. Phase 2 local views/report channel is a separate scope decision.
4. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-shared-assignment/` (ignored)
