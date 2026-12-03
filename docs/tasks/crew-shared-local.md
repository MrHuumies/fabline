# Task card — local-view shared repair bay

- **Task ID:** `factory.power.crew-shared-local.v1`
- **Version:** 0.1.0
- **Status:** Phase 2a audit positive (0159); local movement parity (0160);
  local assignment negative (0161); report memory control (0162); Phase 2c
  report channel implemented separately (0163); no frozen benchmark
- **World:** `factory-0.1.0` + wired power (task-layer crews)
- **Owner:** FABLINE
- **Date:** 2026-12-03
- **Closeout:** [`0066-close-shared-bay-line.md`](../decisions/0066-close-shared-bay-line.md)
- **RFC:** [`0044-shared-local-views.md`](../rfcs/0044-shared-local-views.md)
- **ADR:** [`0064-shared-local-views.md`](../decisions/0064-shared-local-views.md)
- **Related:** Phase 1 `crew-shared-sequential.md`, experiments 0149–0159

## Phenomenon

Three crews repair five failed wires through a single shared repair slot. A crew
only observes a target’s failed state and repair progress when within radius 10;
distances from a crew that cannot see a target are hidden. The task tests
partial-observation coordination with the same actions and resource constraint
as Phase 1.

## Contract

- **Crews:** 3 task-layer crews.
- **Targets:** 5 failed wires.
- **Actions:** move N/E/S/W, wait, repair; joint `6^3 = 216`; at most one repair
  per step.
- **Observation:** Phase 1 35-feature vector, with target status/progress
  zeroed outside the union of crew views and non-visible distances zeroed.
- **Radius:** 10.
- **Episode:** 600 ticks; decision interval 10; repair ticks 6.
- **Success:** all five targets repaired within 600 ticks.
- **No report channel in Phase 2a.**

## Baselines

| Baseline | Rule |
|---|---|
| local assigned | distinct assignment over known failed targets; explore unknown targets when none known |
| local greedy | each crew nearest known failed target; explore unknown otherwise |
| local single | crew 0 only |
| random | uniform legal joint action |
| full assigned | privileged full-view oracle, not a local baseline |

## Results — 0159

Seeds 110150–110154, 5 episodes each; radius 10.

| Policy | Score | Success |
|---|---:|---:|
| full assigned (oracle) | **84.4** | **1.00** |
| local assigned | **69.6** | **0.80** |
| local greedy | 53.6 | 0.68 |
| local single | 26.8 | 0.28 |
| random | 0.0 | 0.00 |

Information gap: **14.8**.

## Gates

| Gate | Threshold | 0159 |
|---|---|---|
| H1 local coordination | local assigned ≥ single +10 | pass, +42.8 |
| H2 local success | ≥0.60 | pass, 0.80 |
| H3 information cost | full ≥ local +10 | pass, +14.8 |
| H4 replay/hash | frozen hash unchanged | pass |
| H5 cost | seeds/episodes/radius reported | pass |

## Learned local movement (0160)

A terrain-aware local move classifier with scripted local assignment/slot scores
69.6 / 0.80, matching local assigned 69.6 / 0.80, beating local greedy
53.6 / 0.68, and trailing the full-view oracle 84.4 / 1.00. All six gates pass;
the 100-episode pilot (76.8) was optimistic. The 14.8-point information gap
remains. See
[`experiments/0160-shared-local-movement`](../experiments/0160-shared-local-movement/summary.md).

## Learned local assignment (0161)

A pairwise local crew→target classifier with scripted movement scores
30.8 / 0.48 vs local assigned 69.6 / 0.80, local greedy 53.6 / 0.68, local
movement 69.6 / 0.80, and full oracle 84.4 / 1.00. H3/H4/H5 fail; the
local-assignment line is closed at this representation. See
[`experiments/0161-shared-local-assignment`](../experiments/0161-shared-local-assignment/summary.md).

## Report memory pilot (0162)

One report per crew with age limits 50–200 ticks leaves local assigned at
69.6 / 0.80, local greedy 53.6 / 0.68, and full oracle 84.4 / 1.00. Phase 2a
already shares the union of current views, so stale reports cannot reveal
unseen targets. Not promoted; a meaningful communication task needs per-crew
observations. See
[`experiments/0162-shared-report-pilot`](../experiments/0162-shared-report-pilot/summary.md).

## Known pitfalls

- Radius 10 is a design choice; do not tune it after the audit.
- Target positions are known; only status/progress is local. This is a sensor
  task, not a search task.
- Full-view assigned is privileged; do not compare it as a local baseline.
- Learned local movement matches local assigned but does not improve it; learned
  local assignment collapses. Shared report memory is a control at the Phase 2a
  union contract; per-crew observations are needed for real communication.
- Task-layer only; not canonical world state.
- Not part of the frozen ladder.

## Next

1. Phase 2c is implemented as `crew-shared-report.md` (0163); a learned reporter
   or graph/uncertainty-aware local assignment is a new pre-registration.
2. Phase 2b report channel is a separate scope decision.
3. A freeze decision requires a separate review and explicit approval.

## Version

`factory.power.crew-shared-local.v1` / 0.1.0. Not a frozen benchmark.
