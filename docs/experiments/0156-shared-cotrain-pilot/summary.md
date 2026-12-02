# Pilot 0156 — Co-trained slot critic on assignment-hybrid states

- **Status:** pilot negative; not promoted; no benchmark freeze
- **Date:** 2026-12-03
- **Type:** exploratory multi-agent / co-trained learned heads
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** exploratory; not committed
- **Benchmark:** none; `factory-v0.6` remains frozen
- **Related:** experiments 0151 (assignment hybrid), 0154 (slot critic),
  0155 (combined pilot)

## Result in one paragraph

**Co-training the slot critic on assignment-hybrid states does not fix the
combined policy.** The co-trained combination scores **62.4 / 0.80**, versus the
0155 combination **64.8 / 0.68**, the assigned-state slot critic **75.6 / 1.00**,
the assignment hybrid **46.0 / 0.88**, and assigned **84.4 / 1.00**. Success
improves over 0155, but score remains below the slot critic alone. The pilot was
not promoted.

## Setup

- Assignment model: 100 teacher episodes, pairwise crew→target classifier.
- Slot critic: 200 states from assignment-hybrid rollouts, 421 rows; for each
  adjacent crew, force that crew to repair, others wait, then continue with the
  assignment-only policy; label final score.
- Model: HistGradientBoostingRegressor, 200 iterations.
- Execution: assignment model + co-trained slot critic + scripted movement.
- Evaluation: seeds 110150–110154, 5 episodes each.

## Results

| Policy | Score | Success |
|---|---:|---:|
| assigned | **84.4** | **1.00** |
| slot critic (0154) | **75.6** | **1.00** |
| combined pilot (0155) | 64.8 | 0.68 |
| **co-trained combined** | **62.4** | **0.80** |
| assignment hybrid (0151, 300 ep) | 46.0 | 0.88 |
| random | 0.0 | 0.00 |

## Why it is not promoted

- **The co-trained critic is still worse than the slot critic alone.** 62.4 vs
  75.6; the assigned teacher’s state distribution and slot choices remain
  stronger.
- **Success improves, score does not.** 0.80 vs 0.68 for 0155, but 62.4 < 64.8.
- **The assignment model is the weak link.** Its states and target switches
  remain noisy; co-training the slot head does not fix assignment errors.
- **A joint actor-critic or learned movement** is a larger pre-registration;
  another head-combination variant would be tuning.

## Next

1. Do not promote or tune the combined/co-trained policy.
2. Keep 0154 as the best learned result (75.6 / 1.00) and 0151 as the
   assignment-only hybrid.
3. A joint actor-critic, learned movement, or a scope/freeze review is the next
   decision.
4. No benchmark freeze.

## Artifacts

- Exploratory script: not committed.
- Raw pilot data: none.
