# Experiment 0180 — True online GRU BC/DAgger on randomized search

- **Status:** complete (negative at the matched budget; line closed at this
  representation; no benchmark freeze)
- **Date:** 2026-12-08
- **Type:** world #2 / recurrent method comparison
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_online_gru.py`
- **CLI:** `python -m fabline drone-online-gru`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0071, experiments 0173–0176, 0179

## Result in one paragraph

**The true online GRU is negative at the matched budget.** BC reaches **0.00
success / 0.0291 score / 1265.7 steps** with 0.60 collisions; two DAgger rounds
×20 only reach **0.45 / 4.8458 / 1581.8**, well below the teacher 1.00 and the
fixed-window GRU reference (BC 0.70, DAgger 1.00). H1, H5, and H6 pass; H2, H3,
and H4 fail, so `positive = false`. The line is closed at this representation
and budget. No benchmark freeze.

## Method

- Task: randomized target y ~ U(20,80), hidden beyond 30 units.
- Model: one-layer GRU with persistent hidden state, hidden 64, linear 2-action
  head; 10 epochs, batch 8, Adam, learning rate 1e-3.
- Training: 20 teacher episodes (10,154 rows); 2 DAgger rounds ×20 online
  student episodes (81,454 rows total); 177.7 s total; BC fit 3.4 s.
- Evaluation: seeds 110150–110169, one episode each.
- Baselines: hover, random, privileged PD, teacher sweep, online GRU BC, online
  GRU DAgger.
- Replay: online DAgger actions on seed 110150 reproduce the final state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 56.40 |
| random | 0.0047 | 0.00 | 0.85 | 1290.5 | 55.74 |
| PD (privileged) | 0.5805 | 0.05 | 0.95 | 71.8 | 45.01 |
| teacher sweep | 10.3918 | 1.00 | 0.00 | 483.8 | 1.00 |
| online GRU BC | 0.0291 | **0.00** | 0.60 | 1265.7 | 52.29 |
| online GRU DAgger | 4.8458 | **0.45** | 0.00 | 1581.8 | 7.50 |

Fixed-window GRU reference (0176): BC 0.70; DAgger 1.00.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 online BC success | online BC ≥0.70 | **fail**, 0.00 |
| H3 online DAgger success | online DAgger ≥0.90 | **fail**, 0.45 |
| H4 near teacher score | online DAgger ≥0.90 × teacher | **fail**, 4.85 vs 9.35 |
| H5 replay/hash | exact | **pass** |
| H6 cost | rows/episodes/seconds reported | **pass**, 81,454 rows / 177.7 s |

`positive = false`; no benchmark freeze.

## Interpretation

- **Persistent hidden state does not help at this budget.** The online GRU
  underfits and then drifts; BC is 0.00 and DAgger only 0.45.
- **Fixed-window GRU remains the stronger recurrent baseline** (BC 0.70,
  DAgger 1.00 in 0176).
- **The negative is specific to this representation and budget.** A larger
  budget or different sequence training is a new pre-registration, not a tune.
- **The replay contract still holds.** The negative is not a determinism issue.
- **No benchmark freeze.**

## Next

1. Do not tune this online GRU budget; close the line at this representation.
2. Two-target search is 0181: scripted sweep 1.00, targets hidden 20/20; no
   learned joint policy.
3. Sensor bias/dropout pilots were not clean enough to promote; do not revive
   them without a new contract.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-random-search.md`](../../tasks/drone-random-search.md)
- Raw results: `results/drone-online-gru/` (ignored)
