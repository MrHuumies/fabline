# RFC 0051 — First drone benchmark scope (`drone-v0.1`)

- **Status:** accepted scope; **`drone-v0.1` frozen** on 2026-12-16 after
  explicit owner approval (ADR 0103); packaged in ADR 0101, reference gates and
  fresh test split revised in ADR 0102; all nine task-validity gates pass on
  test seeds `312000–312009`; old draft H6 failure preserved as history
- **Date:** 2026-12-16
- **Related:** RFC 0046, RFC 0047, RFC 0049, RFC 0050, ADR 0067, ADR 0098,
  [world card](../worlds/drone.md),
  [benchmark protocol](../benchmark.md),
  [coverage map](../coverage-map.md)
- **Benchmark ID:** `drone-v0.1` (frozen 2026-12-16; tag `drone-v0.1`; runner
  and expected summary in `benchmarks/drone-v0.1/`)
- **World:** `drone` world #2, world version `0.1.0`
- **Isolation:** parallel to the frozen factory ladder; never mixed with
  `factory-v0.19` scores

## Summary

Fix the **scope** of the first drone benchmark: four existing task contracts
spanning local spatial control, partial-observability search,
communication/history, and canonical multi-agent collision. This RFC decided
what belongs in `drone-v0.1`; packaging, reference-gate revision, expected
summary, reach audit, and freeze followed in ADR 0101/0102/0103. `drone-v0.1`
was frozen on 2026-12-16 after explicit owner approval.

The first benchmark is deliberately small. World #2 has 55 experiments
(0165–0219) and many diagnostics; `drone-v0.1` selects only tasks that (a) are
observation-limited or canonical-world dependent, (b) have deterministic
replay and seeded task-generation rules, and (c) have scripted and learned
baseline evidence showing a real separation or a clearly documented boundary.

## Selected tasks

| Task ID | Version | Axis | Why included | Anchor evidence |
|---|---|---|---|---|
| `world.drone.gap-waypoint.v1` | 0.1.0 | Local sensing / spatial control | Offset-gap wall requires 16-ray local sensing; target-only PD fails on 0.85 of seeds; good continuous-control entry point | Scripted local 1.00 vs PD 0.15 (0170); 5-episode BC 0.60 → DAgger 1.00 (0171); full-data BC saturated |
| `world.drone.random-search.v1` | 0.1.0 | Partial observability / search / temporal memory | Target hidden beyond 30 units with randomized y; requires sweep and history-aware policy; clean BC/DAgger and frame/GRU gap | Sweep 1.00, target hidden 20/20 (0173); BC 0.05 → DAgger 1.00 (0174); 4-frame BC 0.50 (0175); 12-step GRU BC 0.70 / DAgger 1.00 (0176) |
| `world.drone.noisy-partial-report.v1` | 0.1.0 | Communication / bounded noise / history | Scout/follower report channel with noisy partial coordinate; feed-forward receiver mixed, fixed-window GRU recovers; tests communication and temporal integration | Noisy band 1.00, single-line 0.65, no-report 0.00 (0187); feed-forward BC 0.55 / DAgger 0.70 (0188); GRU BC 0.20 / DAgger 1.00 (0189) |
| `world.drone.collision-swap.v1` | 0.1.1 | Multi-agent / canonical collision | Uses the canonical opt-in collision mechanic (`drone_collision_radius=1.0`) with no task-layer separation wrapper; independent control kills both drones while separation-aware control succeeds | Independent collisions 1.00 / task 0.00; separation-aware 1.00 / 0 collisions / min sep 9.94 (0216); radius 1 safety margin through radius 8 (0217) |

### Standard baseline families

Every selected task must declare, at fixed budgets pinned in the benchmark
spec:

- trivial floors: hover and seeded-random per-drone thrust;
- scripted reference: the task's scripted teacher/controller;
- imitation baselines: compact feedforward BC/DAgger MLPs as standard
  dependency-free benchmarks; fixed-window GRU variants where history is
  required (`random-search`, `noisy-partial-report`) are optional `[train]`
  Torch diagnostics documented by experiments 0176/0189, not required by the
  dev-only expected-summary check;
- for `collision-swap`, the scripted separation-aware teacher plus the local
  BC/DAgger reference from the 0211/0217 pipeline evaluated with canonical
  collision radius 1.0.

An RL baseline (PPO/SAC) is not required to freeze the first draft but if
omitted it must be stated explicitly in the benchmark card. A method is only
comparable when run at the same declared episode/row/compute budget.

### Metrics and report contract

- Primary task metric: task success rate across fixed evaluation seeds
  (canonical task success, including separation/collision rules where the task
  contract defines them).
- Secondary: mean score/return, collision or violation rate, mean steps, mean
  final distance, and the task-specific diagnostics already defined on each
  task card (reports, hidden-at-reset count, min separation).
- Uncertainty: 95% confidence interval over seeds; at least 10 evaluation
  seeds per split, paired comparisons on the same seeds.
- Determinism: replay seed + action log + config reproduces the canonical
  state hash exactly for every task.
- Compute/data accounting: episodes, rows, steps, wall-clock, model budgets,
  and environment versions recorded.
- No drone score is combined with a factory score.

### Splits

- Splits are by **episode seed ranges** (never frames), with disjoint train,
  validation, and test ranges; exact ranges and fresh final-evaluation seeds
  are pinned in the benchmark spec and must not be the development seeds from
  the 0165–0219 experiments.
- Random-search target positions and report-noise draws are seed-derived and
  stay within the split.
- Geometry is fixed per selected task for `drone-v0.1`; geometry/range/wind
  shift suites are robustness probes outside the first frozen suite.
- The benchmark spec must record split manifests/checksums and validate
  disjointness before freeze.

## Why these four, and what is excluded

Included tasks are the cleanest current discriminators across the world's
distinct axes. The following are **deliberately outside `drone-v0.1`**:

- **Blocked-waypoint**: simpler but saturated for BC/DAgger (0168/0169);
  offset-gap subsumes local wall navigation without saturation.
- **Local-waypoint scaffold (0167)**: not a sensing discriminator (target-only
  PD 0.85 > local 0.70).
- **Four-drone collision crossing (0218/0219)**: scripted task audit is
  positive, but the learned local baseline is mixed/negative and the teacher
  misses a fresh seed due parked-target settling (mean final distance 1.1521).
  Excluded until a new pre-registration resolves teacher settling and/or a
  learned baseline.
- **Delay/bouncing-target tasks, delay × speed grids, cross-speed transfer**:
  valuable robustness diagnostics, but they multiply regimes and belong in a
  later robustness benchmark or OOD probe, not the first frozen suite.
- **Cost-aware/noisy report-precision and calibration tasks (0202–0206)**:
  excellent calibration/leakage diagnostics, but the threshold/calibration
  protocol and noise sweep need their own task specification before a
  benchmark freeze.
- **Geometry/range/threshold sweeps (0209, 0212–0215)**: robustness evidence
  for the crossing task, not separate v0.1 tasks.
- **Multi-target search, learned reporters, assignment/formation, and
  3D/contact/manipulation**: missing mechanics or method lines remain open;
  adding them now would be content drift.

## Packaging and freeze status (2026-12-16 frozen)

ADR 0101 packaged the draft: train `[300000, 304000)`, validation
`310000–310009`, compact learned budgets gap 5 + 2×5, random-search 20 + 1×10,
noisy-partial-report 5 + 1×5, and collision-swap 20 + 2×20 local BC/DAgger.
The initial draft test block on `311000–311009` passed 9 of 10 gates but the
old learned-baseline gate H6 failed (noisy feedforward DAgger 0.70 < 0.80;
validation 1.00). No gate was lowered and no test tuning was performed; that
test range is now retired and the failure remains documented history.

ADR 0102 revises the benchmark pre-registration: reference gates now validate
task discrimination, scripted/trivial baselines, replay exactness, and splits
(H1–H9), while learned BC/DAgger results remain reported reference results
including negative/mixed values rather than method-specific freeze gates. It
pins fresh held-out test seeds `312000–312009` before the revised expected
summary run and keeps the noisy task and optional `[train]` GRU diagnostics.
Runner: `python -m fabline benchmark-drone-v01`; expected summary:
`benchmarks/drone-v0.1/expected/summary.json`; artifacts are under
`benchmarks/drone-v0.1/`. The revised draft test block on fresh seeds
`312000–312009` (split digest
`1649ab71489ede98f76916ccd6aa320c462622ba5d615dba85ace0913aa0c599`)
passes **all nine task-validity gates** and all four exact replay checks;
learned noisy feedforward BC 0.00 / DAgger 0.80 remain reported reference
results, not gates. Final run evidence and audit outcomes are in `spec.md`,
`card.md`, and `freeze-review.md`. The benchmark was **frozen as `drone-v0.1`
on 2026-12-16** after explicit owner approval (ADR 0103); status and tag are
recorded, the expected summary is immutable, and changes require a new version.

## Freeze completion

The packaged release contains:

1. `benchmarks/drone-v0.1/benchmark.toml` with pinned task versions, fresh
   train/val/test seed ranges, per-task budgets, metric names, and baselines;
2. benchmark `card.md`, `spec.md`, and `freeze-review.md`;
3. standardized `benchmark-drone-v01` runner and `expected/summary.json`
   check command covering all four tasks and exact replay hashes;
4. task cards aligned with pinned task versions/budgets and draft history;
5. freeze audit proving frozen factory artifacts untouched, no test-seed
   tuning, expected-summary check 0 mismatches, public export scrub clean,
   and headless tests passing;
6. explicit owner approval recorded in ADR 0103 and tag `drone-v0.1`.

## Frozen decisions

Seed ranges are pinned above; compact feedforward budgets use
validation-selected settings; `gap-waypoint` uses the 5-episode BC/DAgger
budget (0171); PPO/SAC is explicitly deferred to v0.2 and noted in the card;
ADR 0102 replaces method-specific learned gates with task-validity reference
gates and pins fresh test seeds `312000–312009`. The final freeze audit and
expected-summary check are complete (0 mismatches; all nine gates pass;
evidence in the benchmark freeze review). `drone-v0.1` was frozen on 2026-12-16
after explicit owner approval (ADR 0103); changes require a new benchmark
version.

## Non-goals and guardrails

- No renderer, human recorder, or renderer/human-data requirement in the
  benchmark core.
- No factory ladder changes or mixing drone/factory scores.
- No 3D/attitude/contact/photoreal scope.
- Do not retune closed lines (including 0219), add mechanics, or change task
  contracts to make methods win during benchmark packaging.
- Headless core remains the source of truth; rendering is a read-only client.
