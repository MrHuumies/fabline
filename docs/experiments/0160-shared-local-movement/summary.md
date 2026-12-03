# Experiment 0160 — Learned local movement on the shared bay

- **Status:** complete (positive baseline; parity with local assigned; no
  benchmark freeze)
- **Date:** 2026-12-03
- **Type:** multi-agent / learned local policy
- **Task:** `factory.power.crew-shared-local.v1` (Phase 2a diagnostic)
- **Code:** `src/fabline/harness/crew_shared_local_movement.py`
- **CLI:** `python -m fabline crew-shared-local-movement`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen; local bay is not
  frozen
- **Related:** experiments 0157 (full-view movement), 0159 (local-view audit)

## Result in one paragraph

**Learned local movement matches the local assigned baseline.** It scores
**69.6 / 0.80**, equal to local assigned, above local greedy **53.6 / 0.68** and
local single **26.8 / 0.28**, and below the full-view assigned oracle
**84.4 / 1.00**. All six gates pass. The 100-episode pilot was better
(76.8 / 0.88), but the pre-registered 300-episode formal is at parity. The
14.8-point full-view information gap remains. **No benchmark freeze.**

## Method

- Environment: Phase 2a local view, radius 10; same actions/reward/slot.
- Assignment: local assigned rule over known failed targets; explore unknown
  targets when none are known.
- Features: local 35-feature observation + target one-hot (5) + crew one-hot
  (3) + 7×7 walkability (49) + relative target endpoint (2).
- Labels: teacher move/wait actions for non-repair rows; repair is scripted.
- Model: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Training: 300 local teacher episodes, seeds 31000–31299; 30,947 rows.
- Execution: local assignment; first adjacent crew with the slot repairs; other
  crews use learned move/wait; wait fallback if masked.
- Evaluation: seeds 110150–110154, 5 episodes each.

## Formal results

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| full assigned (oracle) | **84.4** | **1.00** | 5.0 |
| **local assigned** | **69.6** | **0.80** | 4.8 |
| **local movement** | **69.6** | **0.80** | 4.8 |
| local greedy | 53.6 | 0.68 | 4.6 |
| local single | 26.8 | 0.28 | 3.6 |
| random | 0.0 | 0.00 | 0.04 |

Information gap to full-view assigned: **14.8**.

## Gates

| Gate | Result |
|---|---|
| H1 local teacher success | **pass**, 0.80 |
| H2 learned gap | **pass**, +69.6 over random |
| H3 learned success | **pass**, 0.80 |
| H4 beats local greedy | **pass**, +16.0 |
| H5 near local assigned | **pass**, 69.6 ≥ 66.1 |
| H6 cost/replay | pass, 30,947 rows / 300 episodes |

`positive = true`; no benchmark freeze.

## Interpretation

- **Learned movement is stable but not an improvement.** It matches local
  assigned; the 100-episode pilot was optimistic.
- **The 14.8-point full-view gap remains.** The local view constrains
  assignment/status awareness, not just movement.
- **Not end-to-end local control.** Assignment and slot repair are scripted; a
  learned local assignment or report channel is the next question.
- **No benchmark change.** Phase 1 and `factory-v0.6` are unchanged.

## Next

1. A learned local assignment or Phase 2b report channel is a new
   pre-registration.
2. Do not tune features, radius, repair order, or budget on test.
3. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-shared-local-movement/` (ignored)
