# Pilot 0162 — Shared report memory on the local-view bay

- **Status:** pilot negative/control; not promoted; no benchmark freeze
- **Date:** 2026-12-03
- **Type:** exploratory multi-agent / constrained report channel
- **Task:** `factory.power.crew-shared-local.v1` (Phase 2a baseline)
- **Code:** exploratory; not committed
- **Benchmark:** none; `factory-v0.6` remains frozen
- **Related:** experiments 0159/0160/0161, RFC 0044, ADR 0064

## Result in one paragraph

**A one-report-per-crew, age-limited shared memory does not improve the
local-view task.** Across report ages 50, 100, 150, and 200 ticks, local
assigned stays **69.6 / 0.80**, local greedy **53.6 / 0.68**, local single
**26.8 / 0.28**, and full-view assigned **84.4 / 1.00**. Phase 2a already
shares the union of current crew views; stale reports cannot reveal targets no
crew has seen. The report channel is a control at this observation contract and
was not promoted.

## Setup

- Phase 2a local env, radius 10.
- One report per crew per decision: the visible failed target with the highest
  outage.
- Shared memory age limit 50/100/150/200 ticks.
- Local assigned/greedy/single and full-view assigned oracle.
- Seeds 110150–110154, 5 episodes each.

## Results

| Report age | Local assigned | Local greedy | Single | Full oracle |
|---|---:|---:|---:|---:|
| 50 | 69.6 / 0.80 | 53.6 / 0.68 | 26.8 / 0.28 | 84.4 / 1.00 |
| 100 | 69.6 / 0.80 | 53.6 / 0.68 | 26.8 / 0.28 | 84.4 / 1.00 |
| 150 | 69.6 / 0.80 | 53.6 / 0.68 | 26.8 / 0.28 | 84.4 / 1.00 |
| 200 | 69.6 / 0.80 | 53.6 / 0.68 | 26.8 / 0.28 | 84.4 / 1.00 |

## Why it is not promoted

- **The union already shares current views.** Phase 2a `known` is the union of
  crew visibility; reports only add stale status for already-seen targets.
- **The gap is unseen targets, not stale status.** A report channel cannot
  reveal a target no crew has visited.
- **Exploration or per-crew observation is the missing mechanism.** A meaningful
  communication task needs each crew to see only its own view and to exchange
  reports; that is a separate observation contract.

## Next

1. Do not promote report memory or tune the age/rule on test.
2. A per-crew-observation + report task is a new contract (Phase 2c).
3. A graph/uncertainty-aware local assignment or learned exploration remains
   open.
4. No benchmark freeze.

## Artifacts

- Exploratory script: not committed.
- Raw pilot data: none.
