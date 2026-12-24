# Benchmark card — drone-v0.2

- **Status:** **frozen** — owner approved 2026-12-25 (ADR 0134; tag
  `drone-v0.2`); scope RFC 0054; formal fresh test block passes all nine
  reference gates; immutable release
- **Version:** 0.2.0
- **Date:** 2026-12-25
- **World:** `drone` world #2, world version `0.1.0`
- **Tier:** multi-agent formation/corridor (three fixed-geometry four-drone
  tasks)
- **Plan:** `drone-multiagent-v0.2`
- **Scope RFC:** [RFC 0054](../../docs/rfcs/0054-drone-benchmark-v0.2.md)
- **Packaging ADR:** [ADR 0133](../../docs/decisions/0133-drone-benchmark-v0.2.md)
- **Freeze ADR:** [ADR 0134](../../docs/decisions/0134-drone-v0.2-freeze.md)
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Spec:** [`spec.md`](spec.md)
- **Spec TOML:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-drone-v02 --out results/drone-v0.2`
- **Check:** `python -m fabline benchmark-drone-v02 --out results/drone-v0.2 --check-expected benchmarks/drone-v0.2/expected/summary.json`
- **Predecessor:** frozen `drone-v0.1` remains immutable; factory ladder
  untouched; never mix drone and factory scores

## What is scoped

Three existing four-drone task contracts, fixed at default geometry/velocity:

| Key | Task ID | Version | Axis |
|---|---|---|---|
| corridor-swap | `world.drone.corridor-swap.v1` | 0.1.3 | single-lane canonical collision swap with robust settle-7 teacher |
| formation-convoy | `world.drone.formation-convoy.v1` | 0.1.6 | rotating formation corridor swap with formation-radius ≤11 and corridor band ±20 constraints |
| moving-formation | `world.drone.moving-formation.v1` | 0.1.0 | rotating formation convoy toward moving target velocity `(0.6, 0)` with the same constraints |

Canonical collision radius is opt-in `1.0` for all three; default world
behavior and canonical state are unchanged. Geometry, success rules, and
replay contracts follow the task cards.

## Pinned splits and budgets

Train range `[320000, 324000)`, validation seeds `326000–326009`, fresh test
seeds `328000–328009`; per task 20 teacher + 2 × 20 DAgger training episodes
at train seed start 320000. Split digest:
`6b6caedf2a6832822dbedc4f1feaf666f661b40bbdb17b57f880b0d367ac9118`.

Learned reference baselines use `StandardScaler + MLPRegressor(hidden=(64,
64), max_iter=300, random_state=0)` on the 17-feature local view at sensor
range 60. They are reported reference results (including weak/negative BC and
mixed robustness evidence), not method-specific freeze gates.

## Formal result (fresh test seeds 328000–328009)

All **nine reference gates pass**; all three replays are exact. Learned
BC/DAgger values are reference evidence only.

| Task | Scripted teacher success | Local BC success | Local DAgger success | DAgger collisions / violations | Replay exact |
|---|---:|---:|---:|---:|---|
| corridor-swap | 1.00 | 0.00 | 1.00 | 0.00 / n/a | yes |
| formation-convoy | 1.00 | 0.20 | 1.00 | 0.00 / 0.00 | yes |
| moving-formation | 1.00 | 0.00 | 1.00 | 0.00 / 0.00 | yes |

- **Corridor-swap:** independent PD collides 1.00 / task 0.00; teacher 1.00 /
  0.00 collisions / min min sep 7.23; local DAgger 1.00 / 0 collisions /
  min min sep 5.51 / score 10.4104; local BC 0.00 / 1.00 collisions. Replay
  seed 328000, 434 actions, hash
  `f6990eb921787ca295d1d79961bacfa39da47ef38c5b1bc14a650959c74e85a5`.
- **Formation-convoy:** independent 0.00 / collision 1.00; generic
  separation-aware avoidance 0.00 task / violation 1.00; formation teacher
  1.00 task/world / 0 collisions / 0 formation+corridor violations /
  min min sep 9.37 / peak formation radius 8.91; local DAgger 1.00 / 0
  collisions / 0 violations / min min sep 8.96 / peak 8.96; local BC 0.20 /
  0.30 collisions / 0.80 violations. Replay seed 328000, 471 actions, hash
  `32f3f99202604960218310a13d99416aefe3c4f0e65c42df60dbf25fa5a84bad`.
- **Moving-formation:** independent 0.00 / collision 1.00; generic avoidance
  0.00 / violation 1.00; moving teacher 1.00 task/world / 0 collisions / 0
  violations / min min sep 10.03 / peak formation radius 9.96; local DAgger
  1.00 / 0 collisions / 0 violations / min min sep 9.58 / peak 10.23; local BC
  0.00 / 0.50 collisions / 1.00 violations. Replay seed 328000, 384 actions,
  hash `6d027c66eaff5569d4f6fefd41b0ba2eb946beb5a5bade13ba7e3118d621e24e`.

## Reference gates

| Gate | Threshold | Draft result |
|---|---|---|
| H1 corridor teacher | teacher task ≥0.80, collision ≤0.05, min sep ≥4.0 | pass, 1.00 / 0.00 / 7.23 |
| H2 corridor collision active | independent task ≤0.20, collision ≥0.80 | pass, 0.00 / 1.00 |
| H3 formation teacher | task ≥0.80, world ≥0.80, collision ≤0.05, formation/corridor violation ≤0.05, min sep ≥4.0 | pass, 1.00 / 1.00 / 0.00 / 0.00 / 9.37 |
| H4 formation avoidance fails | independent task ≤0.20 & collision ≥0.80; generic separation-aware task ≤0.20 & violation ≥0.80 | pass, 0.00 & 1.00; 0.00 & 1.00 |
| H5 moving teacher | same robust teacher thresholds | pass, 1.00 / 1.00 / 0.00 / 0.00 / 10.03 |
| H6 moving avoidance fails | same avoidance failures | pass, 0.00 & 1.00; 0.00 & 1.00 |
| H7 trivial floors fail | hover/random task success ≤0.20 all tasks | pass, 0.00 all |
| H8 replay exact | all three exact canonical hashes | pass |
| H9 splits valid | ordered disjoint non-empty ranges + valid digest | pass |

## Caveats

- **Frozen and immutable.** Tag `drone-v0.2`; changes require a new benchmark
  version and pre-registration; do not tune on test seeds.
- **Fixed default geometry only.** Geometry/range/wind/noise/delay/travel/
  velocity/offline-recovery robustness probes remain outside the core suite;
  mixed results (0222/0223, 0226, 0228/0229, 0230, 0233/0235/0238/0241/0244–
  0246, 0248) are documented boundaries, not hidden.
- **Learned reference values are not gates.** Local BC is weak here
  (corridor 0.00, formation 0.20, moving 0.00), while DAgger reaches 1.00 on
  all three; report both honestly.
- **Task-layer constraints.** Formation/corridor limits are task-layer, not
  canonical state; moving targets use existing `target_velocities` (RFC 0048).
- **Excluded content.** Prediction tasks (0242/0248), crossing-swap task-layer
  separation (0247), four-drone collision crossing (0218/0219), robustness
  sweeps, and 3D/contact remain outside v0.2. PPO/SAC is not included and is
  explicitly deferred.
- **CI policy.** GitHub Actions are intentionally manual/occasional (audit
  AUD-007); local `audit_quick.py --full` and freeze audit are the release
  gate.
- **No factory mixing.** Separate world; never compare with `factory-v0.19`.

## Changelog

- 2026-12-25 — draft `drone-v0.2` package created after RFC 0054 approval;
  pre-registered splits/budgets/gates; formal fresh draft test block passes
  all nine reference gates; expected-summary check 0 mismatches; pre-freeze
  audit complete.
- 2026-12-25 — **frozen as `drone-v0.2`** after explicit owner approval
  (ADR 0134); status/expected summary flipped to frozen and tag `drone-v0.2`
  created in private and public repos.
