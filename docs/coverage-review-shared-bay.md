# Scope review — three-crew shared repair bay

- **Status:** complete; recommendation: **do not freeze Phase 1**
- **Date:** 2026-12-03
- **Task:** `factory.power.crew-shared-sequential.v1`
- **Related:** RFC 0043, ADR 0062, ADR 0063,
  [task card](tasks/crew-shared-sequential.md),
  [coverage map](coverage-map.md), experiments 0148–0156
- **Predecessor:** `factory-v0.6` remains the frozen two-crew challenge

## Recommendation

**Do not freeze the shared repair bay as a benchmark yet.** The task is valid
and the resource effect is real, but the evidence is not a benchmark contract:
the best learned result is a hybrid with scripted assignment and movement,
Phase 2 local views are unimplemented, and the frozen expected-summary/runner
surface does not exist.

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

The best learned result is a **movement hybrid at 80.8 / 1.00**, 3.6 below
assigned. Assignment and slot choice remain scripted. Factored BC and naive Q
fail; combined/co-trained heads regress.

## Freeze criteria

| Criterion | Status |
|---|---|
| Task valid and resource-sensitive | **pass** (0149) |
| Scripted standard/challenge decision | **unresolved**: best learned is hybrid |
| End-to-end learned baseline | **missing** (best is assignment/slot/movement hybrid) |
| Phase 2 observation contract | **missing** (local views/report) |
| 40-seed stability block | **missing** (5 seeds ×5) |
| Expected-summary builder | **missing** |
| Immutable benchmark spec/card | **not created** |
| Freeze review + explicit approval | **not requested** |
| Public/private export gate | not prepared for a freeze |

## What a future freeze would require

- Decide **standard vs challenge**:
  - standard only if an end-to-end learned policy reaches the scripted
    success/score gates;
  - challenge if the best learned policy remains a hybrid or success-limited.
- Run a 40-seed block (or document why 5×5 is the frozen block).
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
- **Small seed block.** 5 seeds ×5 episodes is an audit, not a stability block.
- **No expected-summary surface.** A freeze without it is not reproducible.

## Next

1. Keep Phase 1 diagnostic; no benchmark version bump.
2. Run a proper joint actor-critic or learned-movement slice, or scope Phase 2.
3. Re-run this review with a 40-seed block before any freeze.
4. Keep `factory-v0.6` frozen and `factory-v0.19` current.
