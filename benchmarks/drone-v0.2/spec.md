# drone-v0.2 benchmark specification

- **Status:** **frozen** — owner approved 2026-12-25 (ADR 0134; tag
  `drone-v0.2`); immutable benchmark release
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
- **Runner:** `python -m fabline benchmark-drone-v02 --out results/drone-v0.2`
- **Check:** `python -m fabline benchmark-drone-v02 --out results/drone-v0.2 --check-expected benchmarks/drone-v0.2/expected/summary.json`
- **Predecessor:** `drone-v0.1` remains frozen and immutable; factory ladder
  untouched; no score mixing

## Purpose

`drone-v0.2` is the second isolated benchmark for the 2D drone world. It
extends benchmark coverage to **four-drone multi-agent coordination with
canonical collision and task-layer formation/corridor constraints**, fixed at
default geometry. It is deliberately small and separate from `drone-v0.1`.

## Tasks

| Key | Task ID | Version | Axis |
|---|---|---|---|
| corridor-swap | `world.drone.corridor-swap.v1` | 0.1.3 | 4-drone single-lane canonical collision swap; robust settle-7 teacher |
| formation-convoy | `world.drone.formation-convoy.v1` | 0.1.6 | 4-drone rotating formation corridor swap with formation-radius ≤11 and corridor band ±20 |
| moving-formation | `world.drone.moving-formation.v1` | 0.1.0 | 4-drone rotating formation convoy toward moving target velocity `(0.6, 0)` with the same constraints |

Canonical collision radius is opt-in `1.0` for all three; default world
behavior is unchanged. Task geometry, success rules, and replay contracts
follow the task cards.

## Splits and budgets

Splits are disjoint episode-seed ranges; no frame splits. Ranges were verified
unused in tracked repo files on 2026-12-25.

| Task | Train/DAgger budget | Val seeds | Fresh test seeds |
|---|---|---|---|
| corridor-swap | 20 teacher + 2 × 20 DAgger, start 320000 | 326000–326009 | 328000–328009 |
| formation-convoy | 20 teacher + 2 × 20 DAgger, start 320000 | 326000–326009 | 328000–328009 |
| moving-formation | 20 teacher + 2 × 20 DAgger, start 320000 | 326000–326009 | 328000–328009 |

Train range `[320000, 324000)`; all teacher/DAgger seeds must fall inside it
and the runner writes/validates the split manifest and SHA-256 digest.

Learned references use `StandardScaler + MLPRegressor(hidden=(64, 64),
max_iter=300, random_state=0)` on the 17-feature local view at sensor range 60
and are reported as reference results (including negative/mixed values), not
method-specific freeze gates. Optional Torch GRU baselines are excluded.

## Baselines

- **corridor-swap:** independent PD, settle-aware separation-aware teacher
  (`settle_radius=7.0`), hover, seeded random, local BC, local DAgger.
- **formation-convoy:** independent PD, generic separation-aware avoidance,
  formation teacher, hover, seeded random, local BC, local DAgger.
- **moving-formation:** independent PD, generic separation-aware avoidance,
  moving-slot teacher, hover, seeded random, local BC, local DAgger.

## Metrics

Primary: task success rate over fixed test seeds. Secondary: world success,
mean score, collision rate, formation and corridor violation rates where
applicable, mean/peak formation radius, mean/min minimum separation, mean
steps, mean final distance. Expected-summary comparison uses contract
tolerance `rtol=0.03`, `atol=0.02` like `drone-v0.1`; gates replay hashes are
exact.

## Reference gates

| Gate | Threshold |
|---|---|
| H1 corridor teacher | teacher task ≥0.80, collision ≤0.05, min sep ≥4.0 |
| H2 corridor collision active | independent task ≤0.20, collision ≥0.80 |
| H3 formation teacher | task ≥0.80, world ≥0.80, collision ≤0.05, formation violation ≤0.05, corridor violation ≤0.05, min sep ≥4.0 |
| H4 formation avoidance fails | independent task ≤0.20 & collision ≥0.80; generic separation-aware task ≤0.20 & violation ≥0.80 |
| H5 moving teacher | task ≥0.80, world ≥0.80, collision ≤0.05, formation violation ≤0.05, corridor violation ≤0.05, min sep ≥4.0 |
| H6 moving avoidance fails | independent task ≤0.20 & collision ≥0.80; generic separation-aware task ≤0.20 & violation ≥0.80 |
| H7 trivial floors fail | hover and random task success ≤0.20 on all three tasks |
| H8 replay exact | all three tasks reproduce exact state hash on first test seed |
| H9 splits valid | non-empty ordered disjoint ranges and valid digest |

## Formal result (fresh test seeds 328000–328009)

All nine reference gates pass; all three replays are exact; split digest
`6b6caedf2a6832822dbedc4f1feaf666f661b40bbdb17b57f880b0d367ac9118`.

| Task | teacher success | local BC success | local DAgger success | DAgger collisions | replay |
|---|---:|---:|---:|---:|---|
| corridor-swap | 1.00 | 0.00 | 1.00 | 0.00 | exact (`f6990eb9...`) |
| formation-convoy | 1.00 | 0.20 | 1.00 | 0.00 | exact (`32f3f992...`) |
| moving-formation | 1.00 | 0.00 | 1.00 | 0.00 | exact (`6d027c66...`) |

Teacher and local DAgger have zero formation/corridor violations on the two
formation tasks; independent PD collides 1.00 on all tasks; generic
separation-aware avoidance fails formation/corridor constraints (0.00 task /
1.00 violation). Learned values are reference evidence, not gates. Status is `frozen`
(2026-12-25; ADR 0134; tag `drone-v0.2`); the expected summary and all
task/split/budget/gate definitions are immutable.
