# ADR 0098 — Scope the first drone benchmark (`drone-v0.1`, draft)

- **Status:** accepted; scope decision later packaged/revised (ADR 0101/0102)
  and **frozen as `drone-v0.1`** in ADR 0103 (owner approval, 2026-12-16)
- **Date:** 2026-12-16
- **Related:** RFC 0051, RFC 0046, RFC 0047, RFC 0049, RFC 0050, ADR 0067,
  [world card](../worlds/drone.md),
  [benchmark protocol](../benchmark.md),
  [coverage map](../coverage-map.md)

## Context

World #2 now has 55 experiments (0165–0219) across control, local sensing,
partial observability, reporting/noise/delay, robustness, separation, and
canonical collision. It has no benchmark. The project intent warns against a
content treadmill before the first benchmark suite exists, and the benchmark
protocol requires frozen tasks, splits, baselines, reports, and reproducibility.
We need to decide what the first drone benchmark includes before building the
renderer/human recorder and before benchmark packaging/freeze.

## Decision

Scope the first drone benchmark as **`drone-v0.1` (draft, not frozen)** with
four existing task contracts:

1. `world.drone.gap-waypoint.v1` — local sensing / spatial control;
2. `world.drone.random-search.v1` — partial observability / search / temporal
   memory;
3. `world.drone.noisy-partial-report.v1` — communication / bounded noise /
   history;
4. `world.drone.collision-swap.v1` — multi-agent / canonical collision
   (`drone_collision_radius=1.0`).

The scope includes fixed per-task budgets (to be pinned in the benchmark spec),
trivial hover/random floors, scripted references, BC/DAgger and fixed-window
GRU baselines where history is needed, success/score/collision/steps metrics,
95% confidence intervals over at least 10 seeds, exact replay checks, disjoint
fresh episode-seed splits, and compute/data accounting. It excludes the
four-drone collision crossing (0218/0219), delay/bouncing/cost-aware precision
suites, geometry/range/wind sweeps, blocked-waypoint, local-waypoint, and
multi-target/assignment/formation/3D scope for v0.1.

A later benchmark spec/freeze review must pin exact seed ranges and budgets,
add a runner and `expected/summary.json` check, align task cards, pass the
freeze audit, and receive explicit owner approval. This ADR is only the scope
decision; it does not freeze a benchmark.

## Consequences

- RFC 0051 fixes the selected task list and rationale; the first drone
  benchmark now has a concrete scope rather than an open-ended task pool.
- Renderer and human-recording work can proceed as a read-only client of the
  canonical core without waiting for benchmark packaging; benchmark freeze
  remains a separate decision after the runner/expected-summary audit.
- `factory-v0.19` and all frozen factory artifacts remain unchanged; drone and
  factory scores stay separate.
- The 0218/0219 four-drone line is explicitly excluded until a new
  pre-registration addresses teacher settling and/or a learned baseline; the
  mixed 0219 result is not retuned.
- Task cards for the four selected tasks were selected for the draft scope and
  are now included in the frozen `drone-v0.1` release (ADR 0103).

## Alternatives

- **Include all positive drone tasks in v0.1.** Rejected: content treadmill,
  duplicated axes, and suites with mixed evidence.
- **Freeze one task (for example collision-swap) immediately.** Rejected: no
  benchmark runner, expected summary, fresh split contract, or freeze audit;
  one task does not cover the world's distinct axes.
- **Include the four-drone collision crossing in v0.1.** Rejected: teacher
  settling issue and mixed learned baseline 0219 must be resolved in a new
  pre-registration first.
- **Wait for a larger 3D or formation benchmark.** Rejected: scope drift; the
  current world already has enough discriminating content for a first draft.
