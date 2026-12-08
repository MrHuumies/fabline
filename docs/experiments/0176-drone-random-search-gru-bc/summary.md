# Experiment 0176 — Fixed-window GRU BC/DAgger on randomized-target search

- **Status:** complete (positive recurrent comparison; no benchmark freeze)
- **Date:** 2026-12-05
- **Type:** world #2 / recurrent partial-observation method
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_random_search_gru_bc.py`
- **CLI:** `python -m fabline drone-random-search-gru-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0071, experiments 0173–0175

## Result in one paragraph

**A 12-step GRU is much stronger than a matched-budget frame-stack MLP on
randomized-target search.** With only **20 teacher episodes**, GRU BC reaches
**0.70 success / 7.2504 score / 1266.7 steps with zero collisions**; one DAgger
round ×10 recovers **1.00 / 10.3918 / 516.2**, matching the teacher **1.00 /
10.3918 / 483.8**. The matched-budget frame-stack reference is BC 0.15, DAgger
0.95. All six gates pass, including exact replay hash. This is a fixed-window
GRU, not a full-episode hidden-state policy; no benchmark freeze.

## Method

- Task: randomized target y ~ U(20,80), hidden beyond 30 units.
- Observation: 12-step window of the 28-feature local observation (336 inputs).
- Model: one-layer GRU (hidden 64) + linear 2-action head; 10 epochs, batch 32,
  Adam, learning rate 1e-3, seed 0.
- Training: 20 teacher episodes (10,154 rows); 1 DAgger round ×10 (23,803 rows
  total); 81.4 s total; BC fit 9.6 s; 18,178 parameters.
- Evaluation: seeds 110150–110169, one episode each.
- Baselines: hover, random, privileged PD, teacher sweep, GRU BC, GRU DAgger.
- References: matched-budget frame-stack BC 0.15 / DAgger 0.95; full-budget
  frame-stack BC 0.50 with 100 episodes; feedforward BC 0.05.
- Replay: GRU DAgger actions on seed 110150 with the random-target layout
  reproduce the final state hash.

## Pilot (disclosed)

The pilot used the same 20/1×10 budget and gave GRU BC 0.70 and GRU DAgger 1.00.
A matched-budget frame-stack run gave BC 0.15 and DAgger 0.95. The formal block
reuses the 20 standard seeds and is a deterministic budget audit, not a
generalization estimate.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 56.40 |
| random | 0.0047 | 0.00 | 0.85 | 1290.5 | 55.74 |
| PD (privileged) | 0.5805 | 0.05 | 0.95 | 71.8 | 45.01 |
| teacher sweep | 10.3918 | 1.00 | 0.00 | 483.8 | 1.00 |
| **GRU BC** | **7.2504** | **0.70** | **0.00** | 1266.7 | 21.00 |
| **GRU DAgger (1×10)** | **10.3918** | **1.00** | **0.00** | **516.2** | **1.00** |

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 GRU BC improves | GRU BC ≥0.50 | **pass**, 0.70 |
| H3 GRU DAgger success | GRU DAgger ≥0.90 | **pass**, 1.00 |
| H4 near teacher score | GRU DAgger ≥0.90 × teacher | **pass**, equal |
| H5 replay/hash | exact | **pass** |
| H6 cost | rows/episodes/seconds reported | **pass**, 23,803 rows / 81.4 s |

`positive = true`; no benchmark freeze.

## Interpretation

- **Recurrence helps at low data.** GRU BC beats the matched frame-stack BC
  (0.70 vs 0.15) and the full-budget frame-stack BC (0.50) with far fewer
  teacher episodes.
- **DAgger still closes the gap.** One round of 10 on-policy episodes recovers
  teacher parity.
- **This is a fixed-window GRU.** It is not a full-episode hidden-state policy;
  the result does not establish a general recurrent advantage.
- **One task and one distribution.** The comparison is a diagnostic, not a
  benchmark.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. True online recurrent policy — 0180 is negative at the matched budget
   (BC 0.00, DAgger 0.45); fixed-window remains stronger.
2. A wind-shift robustness variant — 0177: nominal BC 0.15, wind BC 0.85,
   wind DAgger 1.00.
3. Do not tune window, hidden size, epochs, DAgger rounds, seeds, or layout on
   test.
4. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-random-search.md`](../../tasks/drone-random-search.md)
- Raw results: `results/drone-random-search-gru-bc/` (ignored)
