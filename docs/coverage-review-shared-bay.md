# Scope review — three-crew shared repair bay

- **Status:** complete; **line closed as diagnostic (ADR 0066); no freeze**
- **Date:** 2026-12-03
- **Task:** `factory.power.crew-shared-sequential.v1`
- **Related:** RFC 0043, ADR 0062, ADR 0063,
  [task card](tasks/crew-shared-sequential.md),
  [coverage map](coverage-map.md), experiments 0148–0156
- **Predecessor:** `factory-v0.6` remains the frozen two-crew challenge

## Recommendation

**Close the shared-bay method line as diagnostic (ADR 0066).** The task is valid
and the 40-seed block is stable, but the best learned result is a hybrid, learned
local assignment/reporting are negative, and the expected-summary/runner
contract is not built. Do not freeze; do not run further head combinations on
the recorded budgets.

The detailed freeze assessment below is retained as the record.


**Do not freeze the shared repair bay as a benchmark yet.** The 40-seed Phase 1
block is stable and Phase 2a/2c observation contracts are valid, but the evidence
is still not a benchmark contract: the best learned results are hybrids with
scripted assignment/slot choice, learned local assignment collapses, the learned
reporter is negative, and the frozen expected-summary/runner surface does not
exist.

Keep it as a Phase 1 diagnostic. Revisit after one of:

1. a proper joint actor-critic or learned-movement baseline, or
2. Phase 2 local views/report channel, or
3. a 40-seed stability block and a separate explicit freeze decision.

## Evidence

### Task validity — 0149

| Policy | Score | Success |
|---|---:|---:|
| assigned | **84.4** | **1.00** |
| greedy | 70.4 | 1.00 |
| single crew | 26.8 | 0.28 |
| random | 0.0 | 0.00 |
| 3-slot assigned | **126.8** | **1.00** |

Slot gap **42.4**; H1–H5 pass. The shared slot is a real constraint, not a
control. Five seeds × five episodes.

### Learned baselines

| Method | Score | Success | Scripted layer |
|---|---:|---:|---|
| factored BC (0150) | 23.6 | 0.36 | none (factored actor) |
| assignment hybrid (0151) | 46.0 | 0.88 | movement/repair |
| one-shot assignment critic (0153) | 37.6 | 0.84 | movement/repair |
| per-step slot critic (0154) | 75.6 | 1.00 | assignment/movement |
| combined pilot (0155) | 64.8 | 0.68 | movement |
| co-trained combined pilot (0156) | 62.4 | 0.80 | movement |
| learned movement (0157) | **80.8** | **1.00** | assignment/slot |
| 40-seed movement (0158) | **88.7** | **1.00** | assignment/slot |
| 40-seed assigned (0158) | **90.9** | **1.00** | — |
| local assigned (0159) | **69.6** | **0.80** | local radius 10 |
| full assigned oracle (0159) | **84.4** | **1.00** | — |
| local movement (0160) | **69.6** | **0.80** | local assignment/slot |
| local assignment (0161) | 30.8 | 0.48 | local movement/slot |
| report memory (0162) | 69.6 | 0.80 | local union; stale reports |
| per-crew report greedy (0163) | 53.6 | 0.68 | one report/crew |
| union-local assigned (0163) | 69.6 | 0.80 | current union |
| joint reporter (0164) | 20.8 | 0.20 | learned report tuple |

The 40-seed block is stable: assigned 90.9/1.00, movement 88.7/1.00 (97.6%),
slot critic 87.25/1.00, slot gap 25.15. The best learned result is a **movement
hybrid**, now only 2.2 below assigned on the stability block. Assignment and
slot choice remain scripted. Factored BC and naive Q fail; combined/co-trained
heads regress.

## Freeze criteria

| Criterion | Status |
|---|---|
| Task valid and resource-sensitive | **pass** (0149) |
| Scripted standard/challenge decision | **unresolved**: best learned is hybrid |
| End-to-end learned baseline | **missing** (best is assignment/slot/movement hybrid) |
| Phase 2 observation contract | **Phase 2a pass** (0159/0160); report memory control (0162); **Phase 2c pass** (0163); learned reporter negative (0164) |
| 40-seed stability block | **pass** (0158: all seven gates) |
| Expected-summary builder | **missing** |
| Immutable benchmark spec/card | **not created** |
| Freeze review + explicit approval | **not requested** |
| Public/private export gate | not prepared for a freeze |

## What a future freeze would require

- Decide **standard vs challenge**:
  - standard only if an end-to-end learned policy reaches the scripted
    success/score gates;
  - challenge if the best learned policy remains a hybrid or success-limited.
- 40-seed block now passes (0158); keep it in the freeze evidence.
- Add `benchmark.toml`, card, spec, expected summary, runner/check, and freeze
  review.
- Verify v0.1–v0.19 assets and default world hash unchanged.
- Reproduce the expected summary with 0 mismatches.
- Sync the public export and release notes.
- Obtain explicit owner approval for the new benchmark version.

## Risks of freezing now

- **Locks a hybrid result.** The best 80.8 movement policy depends on scripted
  assignment/slot; a future end-to-end policy would force a new version.
- **Locks Phase 1.** Local views/report are a planned observation extension;
  freezing now makes a Phase 2 benchmark likely.
- **The 40-seed block is stable**, but it covers baselines/hybrids, not an
  end-to-end policy.
- **No expected-summary surface.** A freeze without it is not reproducible.

## Next

1. Keep Phase 1 diagnostic; no benchmark version bump.
2. Run a proper joint actor-critic or learned-movement slice, or scope Phase 2.
3. Re-run this review with a 40-seed block before any freeze.
4. Keep `factory-v0.6` frozen and `factory-v0.19` current.

## Final decision

The method line is closed. Phase 1/2a/2c remain diagnostic. A future freeze or
new method needs a separate scope decision and explicit owner approval (ADR
0066).
