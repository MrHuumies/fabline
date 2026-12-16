# drone-v0.1 draft freeze review

- **Status:** **draft; not frozen; freeze blocked by H6**
- **Version:** 0.1.0 (draft)
- **Date:** 2026-12-16
- **World:** `drone` world #2, version `0.1.0`
- **Scope:** [RFC 0051](../../docs/rfcs/0051-drone-benchmark-v0.1.md),
  [ADR 0098](../../docs/decisions/0098-drone-benchmark-scope.md),
  [ADR 0101](../../docs/decisions/0101-drone-benchmark-package.md)
- **Card/spec:** [card.md](card.md), [spec.md](spec.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor/factory ladder:** untouched; `factory-v0.19` remains current

## Decision summary

Do **not** freeze `drone-v0.1` in its current state. The draft package,
splits, runner, expected-summary check, and replay checks are implemented, and
the formal draft test block passes **9 of 10 reference gates**; **H6 fails**:

- noisy-partial-report feedforward DAgger test success = **0.70** (< 0.80 gate)
  on held-out test seeds 311000–311009; validation success was **1.00**;
- no gate was lowered and no policy/budget was retuned after seeing test;
- test seeds 311000–311009 were inspected during this draft run, so any H6
  resolution or benchmark change requires a new pre-registration and fresh
  test seeds before a final freeze.

Draft status is truthful: the expected summary is reference/audit evidence,
not an immutable benchmark result.

## Evidence

Formal draft runner:

```bash
.venv/bin/python -m fabline benchmark-drone-v01 \
  --out results/drone-v0.1
```

Expected-summary check (draft reference):

```bash
.venv/bin/python -m fabline benchmark-drone-v01 \
  --out results/drone-v0.1-check \
  --check-expected benchmarks/drone-v0.1/expected/summary.json
```

- Split digest:
  `337d074b2b6eca4b0dbf9fbc1735e4f819c19f19d5dce0cf44f704448be72c49`
- Splits: train `[300000, 304000)`, validation `310000–310009`, test
  `311000–311009`; disjoint manifest validated by H10.
- Replay exact (all four tasks):
  - gap-waypoint: `474581e07003f18b725862cbf6ab7df0248b0f837ce589901e4ee8cfdad7a522`
  - random-search: `4053ba427bcd33207abbe4dc0199af1da8a4b894e47082164c378481efaede55`
  - noisy-partial-report: `75f9baa9cb51bcd40fa5f96941aaa26c33ba12bfab2d58fc65eb69bb7c7da31f`
  - collision-swap: `5361d25c5ce5aba9b01de3be0e0f318a30576e026f91553442cdeec2699aa499`
- Expected-summary check outcome: **pass, 0 mismatches** after normalizing
  in-memory config seed ranges to JSON list types; all metrics and replay
  hashes reproduced exactly. Check command exited 0.

## Draft test results

| Task | Scripted teacher success | BC success | DAgger success | Gate status |
|---|---:|---:|---:|---|
| gap-waypoint | 1.00 | 0.70 | 1.00 | pass |
| random-search | 1.00 | 0.20 | 1.00 | pass |
| noisy-partial-report | 1.00 | 0.20 | **0.70** | **H6 fail** |
| collision-swap | 1.00 | 0.20 | 1.00 | pass |

Collision-swap independent control collides in 1.00 of test episodes; canonical
collision teacher/local DAgger succeed 1.00 with 0 collisions and min mean
separation 11.10/11.23. Random-search and noisy-partial-report targets are
hidden at reset on 100% of test seeds.

## Reference gates

| Gate | Result |
|---|---|
| H1 gap teacher | pass |
| H2 gap DAgger | pass |
| H3 random teacher | pass, target hidden 1.0 |
| H4 random DAgger | pass |
| H5 noisy band | pass, one report, target hidden 1.0 |
| H6 noisy DAgger | **fail**, 0.70 < 0.80 |
| H7 collision teacher | pass |
| H8 collision DAgger | pass |
| H9 replay exact | pass, all four tasks |
| H10 splits valid | pass, disjoint manifest digest |

## Freeze checklist

- [x] Scope fix (RFC 0051 / ADR 0098) and draft package ADR (0101).
- [x] Splits, compact budgets, spec, runner, expected summary, and report writer
      implemented.
- [x] Task contracts and spec/card warnings align with draft status.
- [x] All four replays reproduce exact state hashes.
- [x] Split ranges are disjoint and manifest digest is recorded.
- [x] Expected-summary check exits 0 with 0 mismatches (config tuple/list
      normalization fixed; no metric drift).
- [ ] All reference gates pass — **H6 fails**.
- [ ] Fresh test split available after any H6 fix/change — draft test seeds
      311000–311009 were inspected.
- [x] Frozen factory artifacts and `factory-v0.19` untouched; drone scores do
      not mix with the factory ladder.
- [x] Public export scrub gate clean on final package export.
- [ ] Explicit owner approval — **not requested while H6 is failing**.

## Blocker and possible next decisions

No gate was changed and no test tuning was performed. Resolving H6 requires a
new pre-registration/scope decision with fresh held-out test seeds, for example:

1. **Optional GRU baseline track:** evaluate fixed-window GRU baseline from
   experiments 0176/0189 in a `[train]`-extra benchmark track or separate
   expected-summary mode; requires an explicit dependency policy and fresh test
   seeds.
2. **Document feedforward DAgger as a mixed baseline without an H6 gate:** a
   new ADR/scope decision and fresh test seeds; do not quietly lower H6 on the
   inspected split.
3. **Replace/remove noisy-partial-report from the first frozen suite:** revise
   RFC 0051 scope and choose another validation-audited task, with fresh test
   seeds.
4. **Keep `drone-v0.1` draft-only:** preserve this package as research evidence
   and do not freeze until a later decision.

## Risks

- Validation (1.00) vs test (0.70) gap shows the compact 5+1×5 feedforward
  DAgger budget is not robust on noisy-partial-report; do not treat validation
  results as expected test performance.
- The expected summary is a draft reference; reruns must use
  `--check-expected` and compare against the committed file before any freeze.
- Full draft runner takes on the order of minutes on CPU because of noisy-task
  evaluation; unit tests cover config/splits/summary contracts, not full
  retraining.
- No PPO/SAC baseline is included; state this explicitly in method comparisons.
- Human data/renderer are separate read-only clients and are not part of
  benchmark scoring.

## Audit status

- Formal draft runner: complete; 9/10 gates pass; H6 fails; all replays exact.
- Expected-summary check: pass, 0 mismatches (`--check-expected` exit 0) after
  the config normalization fix; first dry run had only 3 tuple-vs-list config
  mismatches and no metric mismatches.
- Local verification: full pytest suite passed with `-n 2`; ruff and mypy passed;
  link check found 0 broken links; headless smoke passed.
- Public export/scrub gate: clean on final package export.
- Freeze decision: **not frozen / freeze blocked by H6**; no tag or owner
  approval request while the held-out gate is failing.
