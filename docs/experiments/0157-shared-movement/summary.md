# Experiment 0157 — Learned movement on the shared repair bay

- **Status:** complete (positive movement hybrid; best learned result; no
  benchmark freeze)
- **Date:** 2026-12-03
- **Type:** multi-agent / learned movement
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** `src/fabline/harness/crew_shared_movement.py`
- **CLI:** `python -m fabline crew-shared-movement`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen; shared bay is not
  frozen
- **Related:** experiments 0149 (audit), 0151 (assignment), 0154 (slot critic),
  0155/0156 (combined pilots)

## Result in one paragraph

**A terrain-aware learned movement policy nearly closes the scripted gap.** It
scores **80.8 / 1.00**, versus assigned **84.4 / 1.00**, the slot critic
**75.6 / 1.00**, the assignment hybrid **46.0 / 0.88**, factored BC
**23.6 / 0.36**, single **26.8 / 0.28**, and random **0.0**. All six gates pass;
it beats the slot critic and reaches 96% of the assigned score. Assignment and
repair/slot choice remain scripted; only movement is learned. **No benchmark
freeze.**

## Method

- Teacher: `AssignedCrewPolicy`; assignment from `_assignment`.
- Features: 35-feature state + assigned-target one-hot (5) + crew one-hot (3) +
  7×7 walkability window (49) + relative target endpoint (2).
- Labels: teacher move/wait action for non-repair rows (5 classes); repair rows
  excluded because repair is scripted.
- Model: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Training: 300 teacher episodes, seeds 31000–31299; 29,227 rows.
- Execution: scripted assignment; first adjacent crew with the slot repairs;
  other crews use the learned move/wait action over legal moves; wait fallback
  if masked.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.

## Formal results

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| assigned | **84.4** | **1.00** | 5.0 |
| **learned movement** | **80.8** | **1.00** | 5.0 |
| slot critic (0154) | 75.6 | 1.00 | 5.0 |
| greedy | 70.4 | 1.00 | 5.0 |
| assignment hybrid (0151) | 46.0 | 0.88 | 4.8 |
| single crew | 26.8 | 0.28 | 3.6 |
| factored BC (0150) | 23.6 | 0.36 | 3.6 |
| random | 0.0 | 0.00 | 0.04 |

## Gates

| Gate | Result |
|---|---|
| H1 teacher success | **pass**, 1.00 |
| H2 learned gap | **pass**, +80.8 over random |
| H3 learned success | **pass**, 1.00 |
| H4 beats slot critic | **pass**, 80.8 ≥ 75.6 |
| H5 approaches assigned | **pass**, 80.8 ≥ 80.18 |
| H6 cost/replay | pass, 29,227 rows / 300 episodes |

`positive = true`; no benchmark freeze.

## Interpretation

- **Movement was the largest remaining gap.** Replacing BFS with a learned
  terrain-aware move classifier gains 5.2 over the slot critic and 34.8 over
  the assignment hybrid.
- **Near scripted parity.** 80.8 vs 84.4; success 1.00; 96% of assigned score.
- **Still a hybrid.** Assignment and repair/slot choice are scripted; this is
  not fully end-to-end control.
- **The scope review still recommends no freeze.** The best learned result is
  hybrid, Phase 2 local views are missing, and the expected-summary/runner
  contract is not built.
- **No benchmark change.** The shared bay remains diagnostic; `factory-v0.6`
  is unchanged.

## Next

1. Do not tune features, terrain radius, repair ordering, or budget on test.
2. A joint actor-critic or co-trained assignment/slot/movement policy is the
   remaining end-to-end question.
3. Re-run the scope review with a 40-seed block before any freeze.
4. Do not freeze without explicit approval.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-shared-movement/` (ignored)
