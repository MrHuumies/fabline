# Pilot 0152 — Centralized-state factored Q on the shared bay

- **Status:** pilot negative; not promoted; no benchmark freeze
- **Date:** 2026-12-02
- **Type:** exploratory multi-agent / value-based baseline
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** exploratory; not committed
- **Benchmark:** none; `factory-v0.6` remains frozen
- **Related:** experiments 0149 (task audit), 0150 (factored BC negative),
  0151 (assignment hybrid positive)

## Result in one paragraph

**A naive centralized-state, factored Q baseline collapses to 0.0 / 0.00.** A
shared Q regressor sees the 35-feature state plus crew/action one-hots and is
trained on Monte Carlo returns from epsilon-greedy teacher rollouts. At
execution each crew acts greedily on its own Q. It repairs 0.0–0.4 targets and
scores 0 against assigned **84.4 / 1.00**. The pilot was not promoted: the Q
signal and exploration are too weak to be a fair CTDE test, not evidence that
CTDE itself fails.

## Setup

- Shared bay: 3 crews, 5 targets, 600 ticks, one repair slot.
- Features: 35-feature observation + 3-way crew one-hot + 6-way action one-hot.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0.
- Behavior: `AssignedCrewPolicy` with per-crew epsilon exploration.
- Training: 100 episodes at ε=0.2; 300 episodes at ε=0.1.
- Returns: Monte Carlo return-to-go, discount 0.99.
- Execution: per-crew argmax Q over legal actions; repair clamp to one slot;
  wait fallback if masked.

## Results

| Training | Epsilon | Score | Success | Repairs |
|---|---:|---:|---:|---:|
| 100 episodes | 0.20 | 0.0 | 0.00 | 0.4 |
| 300 episodes | 0.10 | 0.0 | 0.00 | 0.0–0.2 |
| assigned reference | — | **84.4** | **1.00** | 5.0 |
| assignment hybrid (0151) | — | **46.0** | **0.88** | 4.8 |
| factored BC (0150) | — | 23.6 | 0.36 | 3.6 |

## Why it is not promoted

- **The Q policy is not a fair CTDE test.** It has no centralized critic over
  joint actions, no actor-critic update, and no counterfactual baseline; it is
  independent Q with a centralized state.
- **Greedy Q selects wait/repair poorly.** The policy does not learn the
  slot-coordinated schedule.
- **More data and less exploration did not help.** 300 episodes at ε=0.1 still
  scored 0.
- **The positive hybrid already exists.** Assignment with scripted slot control
  is 46.0 / 0.88; a proper actor-critic must beat that, not just factored BC.

## Next

1. Do not promote or tune this Q pilot.
2. A proper centralized-critic actor-critic (MAPPO-style) or graph/entity
   encoder is a new pre-registration.
3. Keep 0151 as the positive hybrid boundary.
4. No benchmark freeze.

## Artifacts

- Exploratory script: not committed.
- Raw pilot data: none.
