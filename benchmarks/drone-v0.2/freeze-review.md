# drone-v0.2 freeze review

- **Status:** **frozen** — owner approved 2026-12-25 (ADR 0134); formal fresh
  test block passes all nine reference gates; expected-summary check 0
  mismatches; tag `drone-v0.2`
- **Version:** 0.2.0 (frozen 2026-12-25)
- **Date:** 2026-12-25
- **World:** `drone` world #2, version `0.1.0`
- **Scope:** [RFC 0054](../../docs/rfcs/0054-drone-benchmark-v0.2.md),
  [ADR 0133](../../docs/decisions/0133-drone-benchmark-v0.2.md),
  [ADR 0134](../../docs/decisions/0134-drone-v0.2-freeze.md),
  [preregistration](preregistration.md)
- **Card/spec:** [card.md](card.md), [spec.md](spec.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor/factory ladder:** `drone-v0.1` frozen and immutable;
  `factory-v0.19` untouched; no score mixing

## Decision summary

`drone-v0.2` is **frozen** as a three-task four-drone multi-agent/formation
benchmark after owner approval of RFC 0054, the pinned pre-registration, and
explicit freeze approval (ADR 0134; tag `drone-v0.2`). Formal fresh test seeds
`328000–328009` pass all **nine task-validity reference gates**, all three
exact replay checks, and the expected-summary self-consistency check. Learned
BC/DAgger values are reported reference results, not gates. The frozen
expected summary and all task/split/budget/gate definitions are immutable;
changes require a new benchmark version.

## Evidence

Formal fresh draft run (pre-registered before test seeds):

```bash
.venv/bin/python -m fabline benchmark-drone-v02 \
  --out results/drone-v0.2
```

Expected-summary verification:

```bash
.venv/bin/python -m fabline benchmark-drone-v02 \
  --out results/drone-v0.2-check \
  --check-expected benchmarks/drone-v0.2/expected/summary.json
```

- Split digest:
  `6b6caedf2a6832822dbedc4f1feaf666f661b40bbdb17b57f880b0d367ac9118`
- Splits: train `[320000, 324000)`, validation `326000–326009`, formal fresh
  test `328000–328009`.
- Disjoint manifest validated by H9.
- Replay exact (all three tasks, seed 328000):
  - corridor-swap: `f6990eb921787ca295d1d79961bacfa39da47ef38c5b1bc14a650959c74e85a5`
  - formation-convoy: `32f3f99202604960218310a13d99416aefe3c4f0e65c42df60dbf25fa5a84bad`
  - moving-formation: `6d027c66eaff5569d4f6fefd41b0ba2eb946beb5a5bade13ba7e3118d621e24e`
- Expected-summary check outcome: **pass, 0 mismatches**; full rerun check
  command exited 0 with `draft=true`, `frozen=false`, all 9 gates true, split
  digest `6b6caedf...`, 0 mismatches.
- Local seed-sanity check on validation seeds `326000–326009` also passed all
  nine gates (not used in expected summary).

## Formal draft test results

| Task | Scripted teacher success | Local BC success | Local DAgger success | Replay exact |
|---|---:|---:|---:|---|
| corridor-swap | 1.00 | 0.00 | 1.00 | yes |
| formation-convoy | 1.00 | 0.20 | 1.00 | yes |
| moving-formation | 1.00 | 0.00 | 1.00 | yes |

Corridor independent PD collides 1.00 / task 0.00; teacher 1.00 / 0 collisions
/ min min sep 7.23; local DAgger 1.00 / 0 collisions / min min sep 5.51.
Formation independent 0.00 / collision 1.00; generic separation-aware 0.00 /
violation 1.00; teacher 1.00 / 0 collisions / 0 formation+corridor violations
/ min min sep 9.37 / peak form 8.91; local DAgger 1.00 / 0 / 0 / min sep 8.96
/ peak 8.96; local BC 0.20 / 0.30 collision / 0.80 violation. Moving
independent 0.00 / collision 1.00; generic separation-aware 0.00 / violation
1.00; teacher 1.00 / 0 / 0 / min sep 10.03 / peak 9.96; local DAgger 1.00 /
0 / 0 / min sep 9.58 / peak 10.23; local BC 0.00 / 0.50 collision / 1.00
violation. Trivial hover/random task success 0.00 all tasks. Learned values
are reference evidence, not freeze gates.

## Reference gates

| Gate | Result |
|---|---|
| H1 corridor teacher | pass |
| H2 corridor collision active | pass |
| H3 formation teacher | pass |
| H4 formation avoidance fails | pass |
| H5 moving teacher | pass |
| H6 moving avoidance fails | pass |
| H7 trivial floors fail | pass |
| H8 replay exact | pass |
| H9 splits valid | pass |

## Freeze checklist

- [x] Scope approved (RFC 0054, owner 2026-12-25) and draft package ADR 0133.
- [x] Pre-registration (`preregistration.md`) pinned splits/budgets/gates
      before formal fresh test block; smoke disclosure recorded.
- [x] Runner `benchmark-drone-v02`, split manifest/digest, report writer,
      expected-summary build/check tooling implemented and tested.
- [x] Required source snapshot for review (local ignored result JSON +
      committed expected summary).
- [x] All nine reference gates pass on fresh test seeds `328000–328009`.
- [x] All three replays reproduce exact state hashes.
- [x] Expected-summary check 0 mismatches.
- [x] Learned baselines reported as reference results, not gates.
- [x] `drone-v0.1`, `factory-v0.19`, and frozen assets untouched.
- [x] Public export/scrub clean after package sync.
- [x] Pre-freeze audit completed and recorded (`docs/audits/2026-12-25-drone-v02-freeze-audit.md`).
- [x] Explicit owner approval of freeze recorded in ADR 0134.
- [x] Status flipped to frozen, expected-summary check on frozen tree, tag
      `drone-v0.2` created in private and public repos.

## Risks

- **Frozen and immutable.** Changes require a new benchmark version; do not
  edit tasks, splits, seeds, budgets, gates, or expected summary.
- **Fixed default geometry.** Geometry/range/wind/noise/delay/travel/velocity/
  offline robustness sweeps are outside v0.2 and include mixed/negative
  results; do not claim OOD robustness.
- **Local BC weak on these seeds.** Corridor 0.00, formation 0.20 (0.30
  collisions / 0.80 violations), moving 0.00; DAgger 1.00 all. Reference only.
- **Task-layer constraints.** Formation-radius/corridor limits are task-layer;
  moving targets use existing canonical `target_velocities`.
- **Excluded tasks.** Prediction dynamics (0242/0248), crossing-swap
  task-layer separation (0247), four-drone collision crossing (0218/0219),
  robustness probes, 3D/contact, PPO/SAC (explicitly deferred).
- **Manual CI policy.** GitHub Actions are intentionally manual/occasional
  (audit AUD-007); local `audit_quick.py --full` and freeze audit are the
  release gate.

## Freeze closeout (complete 2026-12-25)

- Full pre-freeze expected check: exit 0, 0 mismatches, gates 9/9,
  `draft=true`, `frozen=false`, split digest
  `6b6caedf2a6832822dbedc4f1feaf666f661b40bbdb17b57f880b0d367ac9118`.
- Pre-freeze audit evidence: `docs/audits/2026-12-25-drone-v02-freeze-audit.md`
  (complete; no blockers).
- Owner approval: explicit owner approval 2026-12-25 (ADR 0134).
- Frozen-tree expected check: rerun exits 0 with 0 mismatches and
  `frozen=true` (see ADR 0134 / frozen-tree check log).
- Tag: `drone-v0.2` created in private and public repos; frozen status recorded
  in `benchmark.toml`, `card.md`, `spec.md`, `freeze-review.md`,
  `expected/summary.json`, and runner constant.
