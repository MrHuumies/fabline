# Experiment 0164 — Centralized joint-report critic

- **Status:** complete (negative; learned-reporter line closed at this
  representation; no benchmark freeze)
- **Date:** 2026-12-03
- **Type:** multi-agent / learned reporter
- **Task:** `factory.power.crew-shared-report.v1` (Phase 2c diagnostic)
- **Code:** `src/fabline/harness/crew_shared_reporter.py`
- **CLI:** `python -m fabline crew-shared-reporter`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen; Phase 2c is not frozen
- **Related:** experiments 0163 (report audit), 0164

## Result in one paragraph

**The centralized joint-report critic collapses.** It scores **20.8 / 0.20**,
versus report greedy **53.6 / 0.68**, report assigned **45.6 / 0.68**, union-local
**69.6 / 0.80**, full-view assigned **84.4 / 1.00**, local single
**26.8 / 0.28**, and random **0.0**. H1/H2/H6 pass; H3 (success ≥0.60), H4
(beat report greedy +10), and H5 (near union-local) fail. The learned-reporter
line is closed at this representation. **No benchmark freeze.**

## Method

- Environment: Phase 2c per-crew one-report channel, radius 10.
- Sample 200 report-greedy states; enumerate report tuples from each crew's
  visible targets plus None.
- For each tuple, clone the state, set reports, continue with report-greedy, and
  label the final score.
- Features: report-channel observation + 3×5 report one-hot.
- Model: HistGradientBoostingRegressor, 200 iterations, random_state 0;
  12,684 rows.
- Execution: choose the highest-predicted report tuple; act with report-greedy.
- Evaluation: seeds 110150–110154, 5 episodes each.

## Formal results

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| full assigned (oracle) | **84.4** | **1.00** | 5.0 |
| union-local assigned (oracle) | **69.6** | **0.80** | 4.8 |
| report greedy | **53.6** | **0.68** | 4.6 |
| report assigned | 45.6 | 0.68 | 4.6 |
| local single | 26.8 | 0.28 | 3.6 |
| **joint reporter** | **20.8** | **0.20** | 2.8 |
| random | 0.0 | 0.00 | 0.04 |

## Gates

| Gate | Result |
|---|---|
| H1 report teacher | **pass**, 0.68 |
| H2 learned gap | **pass**, +20.8 over random |
| H3 learned success | **fail**, 0.20 < 0.60 |
| H4 beats report greedy | **fail**, 20.8 < 63.6 |
| H5 near union-local | **fail**, 20.8 < 62.6 |
| H6 cost/replay | pass, 12,684 rows / 200 states |

`positive = false`; no benchmark freeze.

## Interpretation

- **Report selection is not learned by tuple-score regression.** The critic
  picks tuples that look good under its labels but degrade the episode.
- **The fixed report rule is stronger.** Report greedy 53.6 remains the best
  report-channel baseline; report assigned 45.6 is second.
- **The channel loss is selection + bandwidth.** A learned reporter would need a
  different objective/representation (e.g., counterfactual per-report advantage
  or explicit exploration), not a joint tuple regressor.
- **No benchmark change.** Phase 2c remains diagnostic; Phase 1/2a and
  `factory-v0.6` are unchanged.

## Next

1. Do not tune state sampling, tuple features, model, or budget on test.
2. A graph/uncertainty-aware local assignment or a different communication
   objective is a new pre-registration.
3. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-shared-reporter/` (ignored)
