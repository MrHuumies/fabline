# Experiment 0150 — Factored per-crew BC on the shared repair bay

- **Status:** complete (negative; factored-BC line closed at this budget; no
  benchmark freeze)
- **Date:** 2026-12-02
- **Type:** multi-agent / imitation baseline
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** `src/fabline/harness/crew_shared_bc.py`
- **CLI:** `python -m fabline crew-shared-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen; shared bay is not
  frozen
- **Related:** experiments 0114 (joint BC negative), 0149 (task audit)

## Result in one paragraph

**Factored per-crew BC does not solve the shared repair bay.** A shared
6-action classifier with a crew one-hot scores **23.6 / 0.36**, versus assigned
**84.4 / 1.00**, greedy **70.4 / 1.00**, single crew **26.8 / 0.28**, and random
**0.0**. H2 passes (random +10), but H3 (success ≥0.60) and H4 (beat single
crew) fail. The policy learns some movement/repair behavior but not the
slot-coordinated schedule. A DAgger pilot was worse (11.2 / 0.20) and was not
used. **No benchmark freeze.**

## Method

- Teacher: `AssignedCrewPolicy`.
- Training: 300 teacher episodes, seeds 31000–31299; 54,000 rows (3 crews per
  step).
- Features: 35-feature shared observation + 3-way crew one-hot.
- Labels: per-crew action (6 classes).
- Model: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Execution: per-crew argmax over legal actions; repairs clamped to one slot;
  wait fallback if the joint action is still masked.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.
- Baselines: single, greedy, assigned, random from 0149.

## Formal results

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| assigned | **84.4** | **1.00** | 5.0 |
| greedy | 70.4 | 1.00 | 5.0 |
| single crew | 26.8 | 0.28 | 3.6 |
| random | 0.0 | 0.00 | 0.04 |
| **factored BC** | **23.6** | **0.36** | 3.6 |

## Gates

| Gate | Result |
|---|---|
| H1 teacher success | **pass**, 1.00 |
| H2 learned gap | **pass**, +23.6 over random |
| H3 learned success | **fail**, 0.36 < 0.60 |
| H4 beats single crew | **fail**, 23.6 < 26.8 |
| H5 cost reported | pass, 54,000 rows / 300 episodes |
| H6 replay | pass, frozen hash unchanged |

`negative = true`; no benchmark freeze.

## Interpretation

- **The factored head is not enough.** Reducing 216 joint actions to three
  6-action heads avoids the 0114 collapse at the action level, but the policy
  still does not coordinate the shared slot.
- **It does not beat the single-crew baseline.** 23.6 vs 26.8; the learned
  policy repairs the same 3.6 targets on average but scores slightly lower.
- **DAgger made it worse in the pilot.** 11.2 / 0.20 after two rounds; the
  student states degrade the teacher signal. The formal block is no-DAgger.
- **No benchmark change.** The shared-bay task remains valid (0149); it has no
  positive learned baseline.
- **Close the factored-BC line at this budget.** A CTDE critic, a graph/entity
  encoder, or a larger budget is a new pre-registration.

## Next

1. Do not tune features, model, DAgger, or budget on test.
2. A CTDE/graph policy on the shared bay is a new pre-registration.
3. Phase 2 local views/report channel is a separate scope decision.
4. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-shared-bc/` (ignored)
