# drone-v0.1 freeze review

- **Status:** **frozen** — owner approved 2026-12-16; revised freeze audit
  passed all nine task-validity gates; expected-summary check 0 mismatches;
  tag `drone-v0.1`
- **Version:** 0.1.0 (frozen 2026-12-16)
- **Date:** 2026-12-16
- **World:** `drone` world #2, version `0.1.0`
- **Scope:** [RFC 0051](../../docs/rfcs/0051-drone-benchmark-v0.1.md),
  [ADR 0098](../../docs/decisions/0098-drone-benchmark-scope.md),
  [ADR 0101](../../docs/decisions/0101-drone-benchmark-package.md),
  [ADR 0102](../../docs/decisions/0102-drone-v01-revision.md),
  [ADR 0103](../../docs/decisions/0103-drone-v01-freeze.md)
- **Card/spec:** [card.md](card.md), [spec.md](spec.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor/factory ladder:** untouched; `factory-v0.19` remains current

## Decision summary

**`drone-v0.1` is frozen** as version `0.1.0` on 2026-12-16 after explicit
owner approval (ADR 0103), with tag `drone-v0.1`. ADR 0102 replaced
method-specific learned-baseline gates with task-validity/scripted/trivial
reference gates and pinned fresh held-out test seeds `312000–312009`. The
frozen formal test block passes **all nine reference gates** and all four exact
replay checks. Learned BC/DAgger values remain reported reference results,
including negative/mixed values, rather than freeze gates. The frozen expected
summary and all task/split/budget/gate definitions are immutable; changes
require a new benchmark version.

Historical draft record: the initial draft run on retired test seeds
`311000–311009` passed 9/10 old gates but failed the old learned gate H6
(noisy feedforward DAgger 0.70 < 0.80; validation 1.00). No gate was lowered
and no test tuning was performed on that inspected split; ADR 0102 supersedes
the gate design and uses fresh test seeds.

## Evidence

Frozen benchmark runner:

```bash
.venv/bin/python -m fabline benchmark-drone-v01 \
  --out results/drone-v0.1
```

Expected-summary verification (frozen reference):

```bash
.venv/bin/python -m fabline benchmark-drone-v01 \
  --out results/drone-v0.1-revised-check \
  --check-expected benchmarks/drone-v0.1/expected/summary.json
```

- Revised split digest:
  `1649ab71489ede98f76916ccd6aa320c462622ba5d615dba85ace0913aa0c599`
- Splits: train `[300000, 304000)`, validation `310000–310009`, revised fresh
  test `312000–312009`; retired initial draft test `311000–311009`.
- Disjoint manifest validated by H9.
- Replay exact (all four tasks):
  - gap-waypoint: `517233fa54bcc344b2baf7cd576b6f0e6587e4c79df9cc906915caaaebb5ac81`
  - random-search: `1317eef71641a1c7ce149f19b50df3ce5ecf073761f4179f4d59c1724f40d806`
  - noisy-partial-report: `6b0da625dd44c2ccdd0129d2e4d956523daceda9b89dd75c4fb746ea21ea45f8`
  - collision-swap: `7da23142f75792569eb462285a6de04cd38fbf0fa1a8a4ffa98eaba93422cdeb`
- Expected-summary check outcome: **pass, 0 mismatches**; check command exited
  0 and reproduced all metrics, gate values, and replay hashes exactly.

## Frozen test results

| Task | Scripted teacher success | BC success | DAgger success | Replay exact |
|---|---:|---:|---:|---|
| gap-waypoint | 1.00 | 0.80 | 1.00 | yes |
| random-search | 1.00 | 0.20 | 1.00 | yes |
| noisy-partial-report | 1.00 | 0.00 | 0.80 | yes |
| collision-swap | 1.00 | 0.30 | 1.00 | yes |

Collision-swap independent control collides in 1.00 of test episodes; canonical
collision teacher/local DAgger succeed 1.00 with 0 collisions and mean min
separation 10.94/11.13. Random-search and noisy-partial-report targets are
hidden at reset on 100% of test seeds; noisy-partial-report emits exactly one
report. Trivial hover/random floors have 0.00 success across all four tasks.

## Reference gates

| Gate | Result |
|---|---|
| H1 gap teacher | pass |
| H2 random teacher | pass, target hidden 1.0 |
| H3 noisy band | pass, one report, target hidden 1.0 |
| H4 noisy report gap | pass, no-report 0.00 |
| H5 collision active | pass, independent collision 1.00 |
| H6 collision teacher | pass, 0 collisions |
| H7 trivial floors fail | pass, hover/random 0.00 all tasks |
| H8 replay exact | pass, all four tasks |
| H9 splits valid | pass, disjoint manifest digest |

## Freeze checklist

- [x] Scope fix (RFC 0051 / ADR 0098), package (ADR 0101), and revision
      (ADR 0102) recorded.
- [x] Splits, compact budgets, spec, runner, expected summary, and report writer
      implemented.
- [x] Fresh revised test seeds `312000–312009` pinned before revised draft run.
- [x] Old draft split `311000–311009` retired; old H6 failure preserved as
      history, no gate lowered on inspected split.
- [x] Learned baselines reported as reference results, including negative/
      mixed values, rather than method-specific freeze gates.
- [x] All nine revised task-validity gates pass.
- [x] All four replays reproduce exact state hashes.
- [x] Split ranges are disjoint and manifest digest is recorded.
- [x] Frozen factory artifacts and `factory-v0.19` untouched; drone scores do
      not mix with the factory ladder.
- [x] Expected-summary check exits 0 with 0 mismatches.
- [x] Public export scrub gate clean on final package export.
- [x] Explicit owner approval recorded — **frozen 2026-12-16 (ADR 0103)**.
- [x] Status flipped to frozen and tag `drone-v0.1` created in both repos.
- [x] Docs-only wording correction 2026-12-25 (audit AUD-006): “draft
      reference” -> “frozen reference”; no task/split/seed/gate/expected
      change.

## Risks

- The expected summary is frozen reference evidence; do not edit it or
  benchmark tasks/splits/gates without a new benchmark version and
  pre-registration.
- Learned feedforward noisy-partial-report BC is 0.00 and DAgger 0.80 on test;
  these are reference results, not freeze gates, and do not establish a
  general communication method.
- Full draft runner takes on the order of minutes on CPU because of noisy-task
  evaluation; unit tests cover config/splits/summary contracts, not full
  retraining.
- No PPO/SAC baseline is included; state this explicitly in method comparisons.
- Human data/renderer are separate read-only clients and are not part of
  benchmark scoring.

## Audit status

- Frozen formal runner: complete; 9/9 task-validity gates pass; all four
  replays exact; old draft H6 failure preserved as history.
- Expected-summary check: **pass, 0 mismatches** (`--check-expected` exit 0);
  post-freeze rerun reports `status=frozen`, `draft=false`, `frozen=true`, and
  reproduces all metrics and replay hashes exactly.
- Local verification: full pytest suite passed with `-n 2`; ruff and mypy
  passed; link check found 0 broken links; headless smoke passed.
- Public export/scrub gate: clean on final frozen package export.
- Frozen factory artifacts and `factory-v0.19` untouched; drone/factory scores
  separate.
- Freeze decision: **frozen 2026-12-16 (ADR 0103)** after explicit owner
  approval; status is frozen and tag `drone-v0.1` is created in private and
  public repos.
