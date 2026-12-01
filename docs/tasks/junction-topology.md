# Task card — fixed-downstream junction topology

- **Task ID:** `factory.junction.topology.v1`
- **Version:** 0.1.0
- **Status:** diagnostic; scripted ceiling positive (0128); macro ranker negative (0129); no benchmark freeze
- **World:** `FactoryWorld` + `JunctionConfig(enabled=True)`
- **Owner:** FABLINE
- **Date:** 2026-12-01

## Phenomenon

The downstream line is fixed: one input belt, one assembler, one depot, and a
rock corridor that leaves exactly one tile able to feed the input belt. The
agent chooses the upstream topology. A single furnace underfeeds the assembler;
two furnaces can saturate it, but their outputs must merge before the single
input tile. This makes the splitter/merger routing decision the objective.

## Contract

### Fixed downstream

- input belt `(8, 1)` east;
- assembler `(9, 1)` east;
- depot `(10, 1)` east;
- rock at `(8,0)`, `(8,2)`, `(9,0)`, `(9,2)`, `(10,0)`, `(10,2)`.

Only the tile west of the input belt can feed it.

### Candidate upstreams (v1 macro action)

| Candidate | Entities | Structure |
|---|---:|---|
| `linear` | 8 | miner → furnace → belts → input |
| `merge_miners` | 7 | two miners → merger → one furnace → input |
| `split_merge` | 15 | miner → splitter → two furnaces → merger → input |

For v1 the action is a macro choice among these three candidates. Free-form
building is a later control task, not this card.

### Episode

- 500 ticks, one decision at reset, deterministic.
- Miners sit on ore tiles; other tiles are empty or fixed rock.
- Reward: delivered gears. Secondary metrics: blocked ticks, entity count,
  gears per entity, junction events.

### Observation

A learned ranker uses the `junctions.v1` graph of the built candidate. A future
control task needs an explicit action/observation contract; it is not defined
here.

## Results — 0128

| Candidate | Gears | Blocked | Entities | Gears/entity |
|---|---:|---:|---:|---:|
| linear | 26 | 695 | 8 | 3.25 |
| merge_miners | 26 | 1217 | 7 | 3.71 |
| **split_merge** | **36** | 3131 | 15 | 2.40 |
| random mean | 29.3 | — | — | — |

Split+merge is the scripted ceiling. It uses the merger to combine two furnace
streams into the single input belt; the assembler is then the bottleneck.

## Ranker feasibility — 0129

Fourteen upstream variants (four linear, nine split+merge, one merge-miners)
were audited for label diversity. Delivered gears take only **two values: 26
and 36**; blocked ticks take **14 distinct values (695–3162)**. A throughput
ranker would learn the topology family, not a continuous structural signal. The
macro throughput-ranker line is closed; do not train a model on this binary
label. A free-form control task or a backpressure prediction task is the next
real objective.

## Gates

| Gate | Threshold | 0128 |
|---|---|---|
| H1 fixed downstream | identical in every candidate | pass |
| H2 split gain | split_merge > linear | pass, 36 > 26 |
| H3 merge-miner control | split_merge > merge_miners | pass, 36 > 26 |
| H4 ceiling | split_merge is best | pass |
| H5 backpressure | split_merge blocked > linear | pass, 3131 > 695 |
| H6 determinism | same candidate twice, same hash | pass |
| H7 reported | defaults and metrics reported | pass |

## Known pitfalls

- Only three macro candidates; a table lookup or trivial classifier can solve
  the v1 choice. This is a task-objective audit, not a learned benchmark.
- The reward is deterministic; no seed or stochastic split is defined.
- Split+merge is less entity-efficient (2.40 vs 3.25 gears/entity) and has much
  more blocking. Do not report the ceiling without the trade-off.
- The merger is necessary because the input corridor has one feed tile. If the
  corridor were opened, a direct dual feed could bypass it.
- No free-form build action, learned baseline, replay pin, or frozen benchmark
  yet.
- Do not tune machine capacities or rocks to make the merger win.

## Version

`factory.junction.topology.v1` / 0.1.0. Not a frozen benchmark.
