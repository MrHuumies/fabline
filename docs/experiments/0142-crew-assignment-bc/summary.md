# Experiment 0142 — Learned assignment with scripted control on sequential crews

- **Status:** complete (positive hybrid under gates; partial; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** multi-agent / representation follow-up
- **Task:** `factory.power.crew-sequential.v1` (frozen `factory-v0.6` challenge)
- **Code:** `src/fabline/harness/crew_assignment_bc.py`
- **CLI:** `python -m fabline crew-assignment-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen
- **Related:** experiments 0114 (joint BC negative), 0093–0096

## Result in one paragraph

**Learning only the target assignment, with scripted movement/repair, passes all
five gates but does not solve the end-to-end challenge.** On the frozen test
seeds, assignment BC scores **28.8 / 0.68** versus frozen per-crew BC
**9.2 / 0.20**, 0114 joint BC **0.0 / 0.04**, and single crew **12.0 / 0.28**.
It still trails scripted assigned **33.6 / 1.00** and greedy **32.4 / 1.00**.
The success confidence interval is wide ([0.48, 0.84]), so this is a partial
hybrid result, not a robust solved task. **No benchmark freeze.**

## Data and method

- Frozen task: two crews, five failed targets, 32×32, 500 ticks, 10-tick
  decisions, 6-tick repairs, 36 joint actions, 28-feature shared observation.
- Teacher: deterministic `AssignedCrewPolicy`.
- Training: 300 teacher episodes, seeds 31000–31299, 93,072 pair rows,
  25,920 positives.
- Pair features: shared observation + crew one-hot + target one-hot.
- Model: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Decoder: choose a distinct ordered assignment maximizing summed target
  probability; if one target remains, both crews pursue it.
- Control: scripted `_pursue` BFS movement and repair; wait fallback if masked.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.

## Formal results

| Policy | Score | 95% CI | Success | Repairs |
|---|---:|---:|---:|---:|
| assigned | **33.6** | [20.6, 49.4] | **1.00** | 5.00 |
| greedy | 32.4 | [20.6, 46.8] | 1.00 | 5.00 |
| **assignment BC** | **28.8** | [16.2, 45.0] | **0.68** | 4.56 |
| single crew | 12.0 | [3.2, 29.6] | 0.28 | 3.48 |
| frozen BC | 9.2 | [1.6, 24.2] | 0.20 | 2.48 |
| random | 0.0 | [0.0, 0.0] | 0.00 | 0.00 |

The 0114 joint-action BC reference is **0.0 / 0.04**.

## Gates

| Gate | Result |
|---|---|
| H1 teacher success | **pass**, 1.00 |
| H2 learned gap | **pass**, 28.8 ≥ random +10 |
| H3 learned success | **pass**, 0.68 ≥ 0.60 |
| H4 beats frozen BC | **pass**, 28.8 ≥ 9.2 +10 |
| H5 cost reported | pass, 93,072 rows / 300 episodes / 38.7 s |

`negative = false`; no benchmark freeze.

## Interpretation

- **The coordination layer is learnable.** Assignment BC gains +19.6 score and
  +0.48 success over the frozen per-crew BC, and does not collapse like the
  0114 joint-action classifier.
- **The gap to scripted control remains.** Assigned is +4.8 score and +0.32
  success above the hybrid, so assignment errors still matter; low-level
  control is not the only barrier.
- **This is not end-to-end.** Movement and repair are scripted. The result
  isolates assignment from control; it does not solve the sequential-crew
  challenge.
- **The success interval is wide.** 0.68 on 25 episodes has a 95% CI of
  0.48–0.84; do not claim a robust success rate.
- **No freeze.** `factory-v0.6` remains a challenge.

## Next

1. Do not tune features, model, decoder, episodes, or thresholds on test.
2. A new pre-registration can replace scripted movement with a learned per-crew
   controller, or test a factored end-to-end policy with assignment
   supervision.
3. Keep the 0114 and 0142 results as the joint-control and assignment
   boundaries.
4. Do not freeze without a separate decision.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-assignment-bc/` (ignored)
