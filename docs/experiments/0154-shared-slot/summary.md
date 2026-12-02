# Experiment 0154 — Per-step slot critic on the shared bay

- **Status:** complete (positive hybrid; best learned result on the task; no
  benchmark freeze)
- **Date:** 2026-12-02
- **Type:** multi-agent / per-step centralized critic
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** `src/fabline/harness/crew_shared_slot.py`
- **CLI:** `python -m fabline crew-shared-slot`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen; shared bay is not
  frozen
- **Related:** experiments 0149 (audit), 0151 (assignment hybrid), 0153
  (one-shot assignment critic)

## Result in one paragraph

**A per-step slot critic gives the best learned result on the shared repair
bay.** When multiple crews are adjacent, it chooses which crew gets the single
repair slot. It scores **75.6 / 1.00**, versus assigned **84.4 / 1.00**,
assignment hybrid **46.0 / 0.88**, greedy **70.4 / 1.00**, factored BC
**23.6 / 0.36**, single **26.8 / 0.28**, and random **0.0**. All six gates pass;
it is an 8.8-point gap to the scripted ceiling. Assignment and movement remain
scripted; only the slot choice is learned. **No benchmark freeze.**

## Method

- Collect 200 states from assigned-teacher episodes where more than one crew is
  adjacent to a failed target (415 choice rows).
- For each eligible crew, clone the state, force that crew to repair and the
  others to wait one step, then continue with the assigned teacher; label the
  final score.
- Features: 35-feature state + 3-way crew one-hot.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0.
- Execution: assigned teacher actions; when more than one crew is adjacent, the
  critic chooses the repairing crew and the others wait.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.

## Formal results

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| assigned | **84.4** | **1.00** | 5.0 |
| **slot critic** | **75.6** | **1.00** | 5.0 |
| greedy | 70.4 | 1.00 | 5.0 |
| assignment hybrid (0151) | 46.0 | 0.88 | 4.8 |
| single crew | 26.8 | 0.28 | 3.6 |
| factored BC (0150) | 23.6 | 0.36 | 3.6 |
| random | 0.0 | 0.00 | 0.04 |

## Gates

| Gate | Result |
|---|---|
| H1 teacher success | **pass**, 1.00 |
| H2 critic gap | **pass**, +75.6 over random |
| H3 critic success | **pass**, 1.00 |
| H4 beats assignment hybrid | **pass**, 75.6 ≥ 56.0 |
| H5 approaches assigned | **pass**, 75.6 ≥ 63.3 |
| H6 cost/replay | pass, 415 rows / 200 states |

`positive = true`; no benchmark freeze.

## Interpretation

- **The slot choice is learnable.** A small per-step critic recovers most of the
  scripted gap while keeping assignment/movement scripted.
- **It is the best learned result so far.** 75.6 vs 46.0 for the assignment
  hybrid and 23.6 for factored BC; success is 1.00.
- **It does not beat the scripted assigned ceiling.** 8.8 points remain; the
  teacher’s slot order is still better on some states.
- **Not end-to-end.** Assignment and movement are scripted; a learned movement
  or joint actor-critic remains open.
- **No benchmark change.** The shared bay is a diagnostic; `factory-v0.6` is
  unchanged.

## Next

1. Do not tune state sampling, features, forced rollouts, or budget on test.
2. Combine the assignment hybrid and slot critic, or learn movement, in a new
   pre-registration.
3. Phase 2 local views/report channel is a separate scope decision.
4. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-shared-slot/` (ignored)
