# Experiment 0127 — World split/merge throughput and backpressure audit

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** world mechanic / throughput audit
- **World:** `FactoryWorld` with opt-in junctions (RFC 0042, ADR 0056)
- **Code:** `src/fabline/harness/junction_audit.py`
- **CLI:** `python -m fabline junction-audit`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** experiments 0118–0126, RFC 0042, ADR 0056

## Question

Does the world-level junction mechanic change delivered output and
backpressure, and which topology is responsible? Four fixed layouts separate
splitting, merging, and duplicated downstream capacity.

## Layouts

| Layout | Entities | Structure |
|---|---:|---|
| linear | 7 | miner → furnace → assembler → depot |
| split-only | 15 | miner → splitter → 2 furnaces → 2 assemblers → 2 depots |
| split+merge | 16 | miner → splitter → 2 furnaces → merger → 1 assembler → 1 depot |
| parallel | 14 | two independent miner → furnace → assembler → depot lines |

All layouts use the same 24 × 12 empty grid, 500 ticks, one item per belt, and
the default machine capacities. Junctions are enabled for all layouts so the
comparison is identical; linear/parallel contain no junction entities.

## Metrics

- Delivered gears and ingots.
- Score.
- Total and per-entity blocked ticks.
- Gears per tick and per entity.
- Event counts for `splitter_routed`, `merger_received`, `item_blocked`.
- Final state hash and determinism.

## Pilot (design check)

500 ticks, deterministic layouts:

| Layout | Gears | Blocked ticks | Gears/entity |
|---|---:|---:|---:|
| linear | 26 | 695 | 3.71 |
| split-only | 52 | 488 | 3.47 |
| split+merge | 36 | 2251 | 2.25 |
| parallel | 52 | 1390 | 3.71 |

Pilot read: splitting alone matches two parallel lines with one fewer miner and
much less blocking. Split+merge raises gears over linear (**+38%**) but is less
entity-efficient and far more blocked; the shared assembler is the bottleneck.
The merger is a routing/backpressure primitive, not a throughput multiplier at
these capacities.

## Gates

| Gate | Threshold |
|---|---|
| H1 layouts valid | no overlaps; every layout runs 500 ticks |
| H2 split-only gain | split-only gears > linear gears |
| H3 split+merge gain | split+merge gears > linear gears |
| H4 merger backpressure | split+merge blocked > linear blocked |
| H5 splitter blocking | split-only blocked < parallel blocked |
| H6 splitter matches parallel | split-only gears ≥0.95 × parallel gears |
| H7 determinism | same layout twice gives the same final hash |
| H8 reported | entity counts, output, blocking, and efficiency reported |

## Freeze rule

- All gates pass: report a positive **splitter** audit and a mixed **merger**
  finding. Do not freeze a benchmark; the objective is a fixed topology audit,
  not a task.
- H2/H3 fail: report a negative throughput boundary; do not tune capacities.
- H4 fails: backpressure is not visible; report and inspect the layouts.
- H5/H6 fail: splitting does not match parallel; report the trade-off.
- H1/H7 fail: invalid audit; fix it before any claim.

## Analysis

- Compare split-only vs parallel: one ore source vs two.
- Compare split+merge vs linear: gain and backpressure cost.
- Compare split+merge vs split-only: what the merger adds or costs.
- Report per-entity efficiency and blocked ticks, not only total output.
- Positive/negative results go first.
- This is a mechanic audit, not a frozen task.

## Do not

- Tune machine capacities, belt counts, or layouts to make the merger win.
- Call the audit a benchmark or freeze a task.
- Mix the world mechanic with the 0123–0126 task-layer flow proxy.
- Retune 0124–0126.
