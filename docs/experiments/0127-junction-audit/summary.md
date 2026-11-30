# Experiment 0127 — World split/merge throughput and backpressure audit

- **Status:** complete (positive splitter / mixed merger; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** world mechanic / throughput audit
- **World:** `FactoryWorld` with opt-in junctions (RFC 0042, ADR 0056)
- **Code:** `src/fabline/harness/junction_audit.py`
- **CLI:** `python -m fabline junction-audit`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** experiments 0118–0126, RFC 0042, ADR 0056

## Result in one paragraph

**Splitting is a real throughput primitive; merging is a routing/backpressure
primitive, not a throughput multiplier at these capacities.** Split-only reaches
**52 gears** with one miner and 15 entities, matching two parallel lines (52
gears, 14 entities) while cutting blocked ticks from **1390 to 488**. Split+merge
raises output over a single line (**36 vs 26 gears, +38%**) but costs **2251
blocked ticks** versus 695 and drops to **2.25 gears/entity** versus 3.71: the
shared assembler is the bottleneck. All eight pre-registered gates pass. No
benchmark freeze.

## Layouts

All layouts use a 24 × 12 empty grid, 500 ticks, default machine capacities, and
junctions enabled for an identical comparison. Linear/parallel contain no
junction entities.

| Layout | Entities | Structure |
|---|---:|---|
| linear | 7 | miner → furnace → assembler → depot |
| split-only | 15 | miner → splitter → 2 furnaces → 2 assemblers → 2 depots |
| split+merge | 16 | miner → splitter → 2 furnaces → merger → 1 assembler → 1 depot |
| parallel | 14 | two independent miner → furnace → assembler → depot lines |

## Formal results

| Layout | Gears | Ingots | Blocked | Blocked/entity | Gears/entity |
|---|---:|---:|---:|---:|---:|
| linear | 26 | 0 | 695 | 99.3 | 3.714 |
| split-only | **52** | 0 | **488** | **32.5** | 3.467 |
| split+merge | 36 | 0 | 2251 | 140.7 | 2.250 |
| parallel | **52** | 0 | 1390 | 99.3 | 3.714 |

Event counts:

- split-only: 120 `splitter_routed`, 0 `merger_received`;
- split+merge: 90 `splitter_routed`, 82 `merger_received`;
- linear/parallel: no junction events.

## Gates

| Gate | Result |
|---|---|
| H1 layouts valid | **pass**, no overlaps, all run 500 ticks |
| H2 split-only gain | **pass**, 52 > 26 |
| H3 split+merge gain | **pass**, 36 > 26 |
| H4 merger backpressure | **pass**, 2251 > 695 |
| H5 splitter blocking | **pass**, 488 < 1390 |
| H6 splitter matches parallel | **pass**, 52 ≥ 0.95 × 52 |
| H7 determinism | **pass**, identical final hashes |
| H8 reported | pass |

## Interpretation

- **The splitter is efficient.** One ore source feeds two furnace/assembler
  branches and matches two parallel lines while reducing blocking by 65%.
  The splitter alternates cleanly and does not starve either branch.
- **The merger is correctly implemented but not a throughput win here.** It
  combines two furnace streams into one assembler; the assembler becomes the
  bottleneck, so gears rise only 38% over linear while blocking triples.
- **The merger still matters for routing.** It is the mechanism that lets two
  upstream branches share one downstream machine. A task that fixes the
  downstream machine count (one assembler) can make it the right choice; the
  current open-ended audit shows the trade-off rather than a universal win.
- **Entity efficiency is not free.** Split-only is slightly below parallel per
  entity (3.47 vs 3.71) because it spends one entity on the splitter instead of
  a second miner, but it uses one fewer miner and has much lower blocking.
- **No freeze.** This is a fixed-topology mechanic audit, not a task. A
  world-level task needs a fixed entity/machine budget or a topology-choice
  objective.

## Next

1. Do not freeze a benchmark on this audit.
2. Design a world-level task with a fixed downstream budget (for example, one
   assembler) where split+merge is the scripted ceiling and linear is the
   baseline.
3. Keep the task-layer 0123–0126 proxy separate from the world mechanic.
4. Pin `JunctionConfig` in replay manifests before any junction task is frozen.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/junction-audit/` (ignored)
