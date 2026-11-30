# Experiment 0128 — Fixed-downstream junction topology audit

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** world task / scripted ceiling audit
- **Task:** `factory.junction.topology.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/junction_task.py`
- **CLI:** `python -m fabline junction-task-audit`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0042, ADR 0056, experiments 0127

## Question

Under a **fixed downstream budget** — one assembler, one depot, and one
single-input belt — is split+merge the scripted ceiling among candidate upstream
topologies? This makes the merger's routing value the objective instead of the
open-ended throughput comparison in 0127.

## Fixed downstream

- Input belt at `(8, 1)` faces east.
- Assembler at `(9, 1)` faces east.
- Depot at `(10, 1)` faces east.
- Rock at `(8,0)`, `(8,2)`, `(9,0)`, `(9,2)`, `(10,0)`, `(10,2)`.
- Only the tile west of the input belt can feed it; two upstream branches must
  merge before that tile.

## Candidate upstream topologies

| Candidate | Entities | Structure |
|---|---:|---|
| linear | 8 | miner → furnace → belts → shared input belt |
| merge_miners | 7 | two miners → merger → one furnace → shared input belt |
| split_merge | 15 | miner → splitter → two furnaces → merger → shared input belt |

All candidates use the same 16 × 8 grid, 500 ticks, default machine capacities,
junctions enabled, and the same fixed downstream entities. Miners sit on ore
tiles; rocks enforce the single input corridor.

## Metrics

- Delivered gears (task reward).
- Blocked ticks and blocked per entity.
- Entity count and gears per entity.
- Junction event counts.
- Determinism.

A random topology baseline is the mean of the three scripted candidate rewards.

## Pilot (design check)

| Candidate | Gears | Blocked | Entities |
|---|---:|---:|---:|
| linear | 26 | 695 | 8 |
| merge_miners | 26 | 1217 | 7 |
| split_merge | **36** | 2251 | 15 |

Random mean: **29.3** gears. Split+merge is the scripted ceiling. The merger is
necessary for the two-furnace branch; merge_miners has a merger but is
furnace-limited, and linear underfeeds the assembler.

## Gates

| Gate | Threshold |
|---|---|
| H1 fixed downstream | identical input belt/assembler/depot in every candidate |
| H2 split gain | split_merge gears > linear gears |
| H3 merge-miner control | split_merge gears > merge_miners gears |
| H4 ceiling | split_merge is the best candidate |
| H5 backpressure | split_merge blocked > linear blocked |
| H6 determinism | same candidate twice gives the same final hash |
| H7 reported | entities, gears, blocked, and random mean reported |

## Freeze rule

- All gates pass: report a positive **scripted-ceiling** audit. Do not freeze a
  benchmark; the action space is three macro topologies and no learned policy
  has been tested.
- H2/H3/H4 fail: report a negative task objective; do not tune capacities or
  layouts.
- H1 fails: the fixed-downstream contract is broken; fix it first.
- H5 fails: backpressure is not visible; inspect the layouts.

## Analysis

- Compare split_merge vs linear (does the second furnace help?).
- Compare split_merge vs merge_miners (is the merger enough without splitting?).
- Report the random baseline and entity efficiency.
- Positive/negative results go first.
- This is a task-objective audit, not a learned benchmark.

## Do not

- Tune capacities, rocks, or layouts to make split+merge win.
- Freeze a benchmark on three macro candidates.
- Call the 0123–0126 task-layer proxy a world task.
- Retune 0124–0127.
