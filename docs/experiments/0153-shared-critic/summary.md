# Experiment 0153 — Centralized assignment critic on the shared bay

- **Status:** complete (mixed; critic fails the hybrid and assigned-closeness
  gates; no benchmark freeze)
- **Date:** 2026-12-02
- **Type:** multi-agent / centralized critic
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** `src/fabline/harness/crew_shared_critic.py`
- **CLI:** `python -m fabline crew-shared-critic`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen; shared bay is not
  frozen
- **Related:** experiments 0149 (task audit), 0151 (assignment hybrid), 0152
  (factored-Q pilot)

## Result in one paragraph

**The centralized assignment critic is mixed: it is a usable learned baseline
but does not beat the pairwise assignment hybrid.** It scores **37.6 / 0.84**
versus single crew **26.8 / 0.28**, factored BC **23.6 / 0.36**, assignment
hybrid **46.0 / 0.88**, assigned **84.4 / 1.00**, and random **0.0**. H1/H2/H3/
H6 pass; H4 (beat the hybrid by +10) and H5 (75% of assigned) fail. The 27-seed
pilot was optimistic (67.6 / 1.00); the formal 150-seed block is lower.
**No benchmark freeze.**

## Method

- Enumerate the 60 distinct initial 3-crew assignments over 5 targets.
- For each of 150 training seeds, simulate every assignment with a
  fixed-assignment scripted controller: pursue the assigned target; when
  repaired, reassign to the nearest unassigned failed target; clamp repairs to
  one slot.
- Label each assignment with the final score; 9,000 rows.
- Features: reset observation + assignment one-hot + crew-target distances +
  failed flags.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0.
- Execution: choose the highest-predicted initial assignment; run the
  fixed-assignment controller for the episode.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.

## Formal results

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| assigned | **84.4** | **1.00** | 5.0 |
| greedy | 70.4 | 1.00 | 5.0 |
| assignment hybrid (0151) | **46.0** | **0.88** | 4.8 |
| **assignment critic** | **37.6** | **0.84** | 4.8 |
| single crew | 26.8 | 0.28 | 3.6 |
| factored BC (0150) | 23.6 | 0.36 | 3.6 |
| random | 0.0 | 0.00 | 0.04 |

## Gates

| Gate | Result |
|---|---|
| H1 teacher success | **pass**, 1.00 |
| H2 critic gap | **pass**, +37.6 over random |
| H3 critic success | **pass**, 0.84 ≥ 0.60 |
| H4 beats assignment hybrid | **fail**, 37.6 < 56.0 |
| H5 approaches assigned | **fail**, 37.6 < 63.3 |
| H6 cost/replay | pass, 9,000 rows / 150 seeds |

`positive = false`; no benchmark freeze.

## Interpretation

- **The critic is a usable but weaker learned baseline.** It beats single and
  factored BC, but the pairwise assignment hybrid is better.
- **The pilot was optimistic.** 27 training seeds gave 67.6 / 1.00; 150 seeds
  give 37.6 / 0.84. Report the formal block, not the pilot.
- **Initial-assignment ranking is not enough.** A fixed initial assignment plus
  nearest reassignment loses to the hybrid's per-step assignment.
- **No benchmark change.** The shared bay remains valid; 0151 remains the best
  learned baseline.
- **Close the critic line at this representation.** A proper actor-critic or a
  per-step centralized critic is a new pre-registration.

## Next

1. Do not tune features, assignments, controller, or budget on test.
2. A per-step centralized critic or proper actor-critic is the next learned
   method.
3. Phase 2 local views/report channel is a separate scope decision.
4. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-shared-critic/` (ignored)
