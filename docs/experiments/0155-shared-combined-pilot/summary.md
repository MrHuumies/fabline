# Pilot 0155 — Combined assignment + slot critic on the shared bay

- **Status:** pilot negative; not promoted; no benchmark freeze
- **Date:** 2026-12-03
- **Type:** exploratory multi-agent / combined learned heads
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** exploratory; not committed
- **Benchmark:** none; `factory-v0.6` remains frozen
- **Related:** experiments 0151 (assignment hybrid), 0154 (slot critic)

## Result in one paragraph

**Naively combining the two learned heads is worse than the slot critic alone.**
Assignment model + slot critic + scripted movement scores **64.8 / 0.68**,
versus the per-step slot critic **75.6 / 1.00** and the 300-episode assignment
hybrid **46.0 / 0.88**. The slot critic was trained on assigned-teacher states
and does not transfer to the assignment-hybrid state distribution. The pilot was
not promoted.

## Setup

- Assignment model: pairwise crew→target classifier, 100 teacher episodes.
- Slot critic: 200 multi-adjacent states from assigned-teacher episodes, 415
  rows, HistGradientBoostingRegressor 200.
- Execution: assignment decoder, scripted `_pursue` movement, slot critic when
  multiple crews are adjacent.
- Evaluation: seeds 110150–110154, 5 episodes each.

## Results

| Policy | Score | Success |
|---|---:|---:|
| assigned | **84.4** | **1.00** |
| slot critic (0154) | **75.6** | **1.00** |
| **combined pilot** | **64.8** | **0.68** |
| assignment hybrid (0151, 100 ep pilot) | 64.8 | 0.88 |
| assignment hybrid (0151, 300 ep formal) | 46.0 | 0.88 |
| factored BC (0150) | 23.6 | 0.36 |
| random | 0.0 | 0.00 |

## Why it is not promoted

- **Distribution shift.** The slot critic is trained on assigned-teacher states;
  the assignment model produces different states and repair timing.
- **The combination lowers success.** 0.68 vs 1.00 for the slot critic and 0.88
  for the assignment hybrid.
- **No simple gate fixes it.** A gated/threshold combination would be tuning on
  test.
- **A joint actor-critic or co-trained heads** is a larger pre-registration; a
  naive combination is not a method result.

## Next

1. Do not tune the combined policy or gate it on test.
2. A joint actor-critic, co-trained assignment/slot heads, or learned movement
   is a new pre-registration.
3. Keep 0154 as the best learned result (75.6 / 1.00) and 0151 as the
   assignment-only hybrid.
4. No benchmark freeze.

## Artifacts

- Exploratory script: not committed.
- Raw pilot data: none.
