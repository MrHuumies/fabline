# Experiment 0159 — Local-view shared repair bay (Phase 2a)

- **Status:** complete (positive Phase 2a audit; no learned local policy; no
  benchmark freeze)
- **Date:** 2026-12-03
- **Type:** multi-agent / partial-observation task audit
- **Task:** `factory.power.crew-shared-local.v1` (new diagnostic; no frozen
  benchmark)
- **Code:** `src/fabline/env/crew_shared_local.py`,
  `src/fabline/harness/crew_shared_local.py`
- **CLI:** `python -m fabline crew-shared-local`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen
- **Related:** RFC 0044, ADR 0064, experiments 0149/0154/0157/0158

## Result in one paragraph

**Radius-10 local views create a valid, scripted-solvable partial-observation
task.** Local assigned scores **69.6 / 0.80**, local greedy 53.6 / 0.68, local
single 26.8 / 0.28, random 0.0, and the full-view assigned oracle 84.4 / 1.00.
The information gap is **14.8**; H1–H5 pass. There is no learned local policy yet
and no benchmark freeze.

## Method

- Same shared-bay actions/reward: 3 crews, 5 targets, 600 ticks, one repair slot.
- Local observation: a target’s failed state and progress are visible only if a
  crew is within radius 10; distances from a crew that cannot see the target are
  zeroed.
- Local baselines: local assigned, local greedy, local single, random.
- Full-view assigned is a privileged oracle, not a local baseline.
- Evaluation: seeds 110150–110154, 5 episodes each.

## Formal results

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| full assigned (oracle) | **84.4** | **1.00** | 5.0 |
| **local assigned** | **69.6** | **0.80** | 4.8 |
| local greedy | 53.6 | 0.68 | 4.6 |
| local single | 26.8 | 0.28 | 3.6 |
| random | 0.0 | 0.00 | 0.04 |

Information gap: **14.8**.

## Gates

| Gate | Result |
|---|---|
| H1 local coordination | **pass**, +42.8 over single |
| H2 local success | **pass**, 0.80 |
| H3 information cost | **pass**, +14.8 |
| H4 replay/hash | pass |
| H5 cost | pass, radius/seeds/episodes reported |

`positive = true`; no benchmark freeze.

## Interpretation

- **Local views are a real information constraint.** The same scripted
  assignment loses 14.8 points and 0.20 success when target status is local.
- **The task remains solvable.** Local assigned succeeds on 0.80 of episodes;
  local greedy on 0.68.
- **This is a sensor task, not a search task.** Target positions are known;
  only status/progress is local.
- **No learned local policy yet.** The 0157 movement model is full-view; a local
  learned policy is a new pre-registration.
- **No benchmark change.** Phase 1 and `factory-v0.6` are unchanged.

## Next

1. A learned local policy on Phase 2a is a new pre-registration.
2. Phase 2b report channel is a separate scope decision.
3. Do not tune radius, seeds, or local policies on test.
4. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-shared-local/` (ignored)
