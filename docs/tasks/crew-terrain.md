# Task card — terrain-aware sequential crews

- **Task ID:** `factory.power.crew-terrain.v1`
- **Version:** 0.1.0
- **Status:** diagnostic; 0143 terrain end-to-end positive but partial; no frozen
  benchmark
- **World:** `factory-0.1.0` + wired power (task-layer crews)
- **Owner:** FABLINE
- **Date:** 2026-12-02
- **ADR:** [`0060-terrain-crew-observation.md`](../decisions/0060-terrain-crew-observation.md)
- **Related:** `factory.power.crew-sequential.v1`, experiments 0114/0142/0143

## Phenomenon

Two repair crews move through a repair yard with failed wires. The frozen
sequential-crew observation has no terrain, so a learned movement controller
cannot reproduce the scripted BFS pathfinder. This variant exposes a local
walkability window around each crew and a relative target endpoint, and asks
whether learned assignment + learned movement can control the crews without a
scripted pathfinder.

This is a **task-layer observation variant**, not canonical world state.

## Contract

- **Observation:** the 28-feature shared state; movement adds a 7×7 walkability
  window (radius 3) around the crew and the relative nearest endpoint of the
  assigned target.
- **Actions:** per crew, move N/E/S/W, wait, repair; joint action `6^2 = 36`
  with legal masks.
- **Reward:** time-weighted restored production plus repair/progress bonuses.
- **Episode:** 500 ticks; decision interval 10; repair ticks 6.
- **Success:** all five targets repaired within 500 ticks.
- **Hidden state:** terrain outside the 7×7 window is unobserved.
- **Teacher:** deterministic `AssignedCrewPolicy`.
- **No scripted pathfinder at execution.** Assignment and movement are learned.

## Baselines

| Baseline | Rule |
|---|---|
| single_crew | crew 0 repairs; crew 1 waits |
| greedy | each crew pursues its nearest failed target |
| assigned | distinct nearest-pair assignment with scripted BFS |
| random | uniform legal joint action |
| bc | frozen per-crew BC, 50 episodes + DAgger |
| frozen_end_to_end | learned assignment + learned movement on the 28-feature state |
| terrain_end_to_end | learned assignment + learned movement on terrain features |

## Results — 0143

Seeds 110150–110154, 5 episodes each; 300 teacher episodes.

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| assigned | **33.6** | **1.00** | 5.00 |
| greedy | 32.4 | 1.00 | 5.00 |
| **terrain end-to-end** | **27.2** | **0.68** | 4.48 |
| frozen end-to-end | 14.8 | 0.28 | 2.60 |
| single crew | 12.0 | 0.28 | 3.48 |
| frozen BC | 9.2 | 0.20 | 2.48 |
| random | 0.0 | 0.00 | 0.00 |

## Gates

| Gate | Threshold | 0143 |
|---|---|---|
| H1 teacher success | ≥0.60 | pass, 1.00 |
| H2 frozen gap | ≥ random +10 | pass, 14.8 |
| H3 frozen success | ≥0.60 | fail, 0.28 |
| H4 terrain gap | ≥ random +10 | pass, 27.2 |
| H5 terrain success | ≥0.60 | pass, 0.68 |
| H6 terrain beats frozen | ≥ frozen +10 | pass, 27.2 |
| H7 cost reported | rows/episodes/seconds | pass |

`terrain_positive = true`; no benchmark freeze.

## Known pitfalls

- The 7×7 window is local; terrain beyond it is hidden and can force detours the
  policy cannot anticipate.
- The success rate 0.68 has a wide 95% CI [0.48, 0.84].
- The terrain variant is not the frozen 28-feature task; do not compare it as if
  the observation contract were identical.
- Assignment is still learned from the shared 28-feature state; only movement
  sees terrain.
- Task-layer state only; not part of the canonical factory hash.
- Do not tune grid radius, features, models, budget, or seeds after 0143.

## Next

1. Keep `factory-v0.6` frozen; this variant is diagnostic.
2. A new pre-registration can test a larger local view, a learned map encoder,
   or a partial-view communication task.
3. Do not freeze without a separate decision.

## Version

`factory.power.crew-terrain.v1` / 0.1.0. Not a frozen benchmark.
