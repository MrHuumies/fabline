# Experiment 0163 — Per-crew observations with a one-report channel

- **Status:** complete (positive Phase 2c audit; no learned reporter; no
  benchmark freeze)
- **Date:** 2026-12-03
- **Type:** multi-agent / communication task audit
- **Task:** `factory.power.crew-shared-report.v1` (Phase 2c diagnostic; no frozen
  benchmark)
- **Code:** `src/fabline/env/crew_shared_report.py`,
  `src/fabline/harness/crew_shared_report.py`
- **CLI:** `python -m fabline crew-shared-report`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen
- **Related:** RFC 0045, ADR 0065, experiments 0159–0162

## Result in one paragraph

**Per-crew observations with one report per crew create a valid communication
task.** Report greedy scores **53.6 / 0.68**, versus local single
**26.8 / 0.28**, union-local assigned **69.6 / 0.80**, full-view assigned
**84.4 / 1.00**, report assigned **45.6 / 0.68**, and random **0.0**. The
communication cost against union-local is **16.0**; the full-view gap is
**30.8**. H1–H6 pass. There is no learned reporter yet and no benchmark freeze.

## Method

- Each crew sees only its own radius-10 target status/progress.
- Each crew reports one target per decision: nearest visible failed target, or
  nearest visible target if none failed.
- The dispatcher sees only reported targets (status/progress and map distances);
  unreported targets are unknown.
- Baselines: report assigned, report greedy, local single, random.
- Union-local assigned and full-view assigned are comparators/oracles, not
  report baselines.
- Evaluation: seeds 110150–110154, 5 episodes each.

## Formal results

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| full assigned (oracle) | **84.4** | **1.00** | 5.0 |
| union-local assigned (oracle) | **69.6** | **0.80** | 4.8 |
| **report greedy** | **53.6** | **0.68** | 4.6 |
| report assigned | 45.6 | 0.68 | 4.6 |
| local single | 26.8 | 0.28 | 3.6 |
| random | 0.0 | 0.00 | 0.04 |

Communication cost vs union-local: **16.0**; full-view gap: **30.8**.

## Gates

| Gate | Result |
|---|---|
| H1 report coordination | **pass**, +26.8 over single |
| H2 report success | **pass**, 0.68 |
| H3 communication cost | **pass**, +16.0 |
| H4 full-view gap | **pass**, +30.8 |
| H5 replay/hash | pass |
| H6 cost | pass, radius/seeds/episodes reported |

`positive = true`; no benchmark freeze.

## Interpretation

- **The one-report channel is a real constraint.** Report greedy loses 16.0
  points and 0.12 success against union-local views.
- **Report selection matters.** Report greedy (53.6) beats report assigned
  (45.6); a learned reporter could improve selection.
- **A large full-view gap remains.** 30.8 points; communication alone does not
  recover unseen targets.
- **No learned reporter yet.** A learned report policy or exploration-aware
  policy is the next method.
- **No benchmark change.** Phase 1/2a and `factory-v0.6` are unchanged.

## Next

1. A learned reporter on Phase 2c is a new pre-registration.
2. Do not tune radius, report rule, seeds, or policies on test.
3. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-shared-report/` (ignored)
