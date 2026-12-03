# Experiment 0161 — Learned local assignment on the shared bay

- **Status:** complete (negative; local-assignment line closed at this
  representation; no benchmark freeze)
- **Date:** 2026-12-03
- **Type:** multi-agent / learned local assignment
- **Task:** `factory.power.crew-shared-local.v1` (Phase 2a diagnostic)
- **Code:** `src/fabline/harness/crew_shared_local_assignment.py`
- **CLI:** `python -m fabline crew-shared-local-assignment`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen; local bay is not
  frozen
- **Related:** experiments 0159 (local audit), 0160 (local movement)

## Result in one paragraph

**Learned local assignment collapses.** It scores **30.8 / 0.48**, versus local
assigned **69.6 / 0.80**, local movement **69.6 / 0.80**, local greedy
**53.6 / 0.68**, local single **26.8 / 0.28**, full-view assigned
**84.4 / 1.00**, and random **0.0**. H1/H2/H6 pass; H3 (success ≥0.60), H4
(beat local greedy +10), and H5 (near local assigned) fail. The local assignment
line is closed at this representation. **No benchmark freeze.**

## Method

- Environment: Phase 2a local view, radius 10.
- Pair features: local 35-feature observation + crew one-hot (3) + target
  one-hot (5).
- Labels: local assigned rule over known failed targets; unknown-target
  exploration rows are not labeled.
- Model: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Training: 300 local teacher episodes, seeds 31000–31299; 102,995 rows.
- Decoder: distinct known-failed-target assignment maximizing summed
  probability; fall back to local unknown-target exploration when none are
  known.
- Movement/repair: scripted local `_pursue` and slot clamp.
- Evaluation: seeds 110150–110154, 5 episodes each.

## Formal results

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| full assigned (oracle) | **84.4** | **1.00** | 5.0 |
| local assigned | **69.6** | **0.80** | 4.8 |
| local movement (0160) | **69.6** | **0.80** | 4.8 |
| local greedy | 53.6 | 0.68 | 4.6 |
| **local assignment** | **30.8** | **0.48** | 3.8 |
| local single | 26.8 | 0.28 | 3.6 |
| random | 0.0 | 0.00 | 0.04 |

## Gates

| Gate | Result |
|---|---|
| H1 local teacher success | **pass**, 0.80 |
| H2 learned gap | **pass**, +30.8 over random |
| H3 learned success | **fail**, 0.48 < 0.60 |
| H4 beats local greedy | **fail**, 30.8 < 63.6 |
| H5 near local assigned | **fail**, 30.8 < 66.1 |
| H6 cost/replay | pass, 102,995 rows / 300 episodes |

`positive = false`; no benchmark freeze.

## Interpretation

- **The pairwise assignment model does not transfer to local states.** It
  scores below local greedy and far below local assigned.
- **The 14.8-point full-view gap is not assignment-only.** Learned movement
  matches local assigned (69.6), while learned assignment collapses; the local
  status mask and exploration/decoder interaction remain hard.
- **Close the local-assignment line.** A graph/uncertainty-aware assignment or
  Phase 2b report channel is a new pre-registration.
- **No benchmark change.** Phase 1 and `factory-v0.6` are unchanged.

## Next

1. Do not tune features, decoder, exploration, or budget on test.
2. A graph/uncertainty-aware local assignment or Phase 2b report channel is the
   next method.
3. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-shared-local-assignment/` (ignored)
