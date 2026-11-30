# Experiment 0128 — Fixed-downstream junction topology audit

- **Status:** complete (scripted-ceiling positive; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** world task / scripted ceiling audit
- **Task:** `factory.junction.topology.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/junction_task.py`
- **CLI:** `python -m fabline junction-task-audit`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0042, ADR 0056, experiments 0127

## Result in one paragraph

**A fixed downstream budget makes the merger relevant.** With one assembler,
one depot, and a single-input corridor, split+merge delivers **36 gears** versus
**26** for linear and **26** for the merge-miner control; the random macro mean
is **29.3**. All seven pre-registered gates pass, so split+merge is the scripted
ceiling for this task objective. The cost is real: **3131 blocked ticks** and
**2.40 gears/entity** versus 695 and 3.25 for linear. No benchmark freeze; the
v1 action is a macro choice among three candidates.

## Fixed downstream

- Input belt `(8, 1)` east; assembler `(9, 1)` east; depot `(10, 1)` east.
- Rock at `(8,0)`, `(8,2)`, `(9,0)`, `(9,2)`, `(10,0)`, `(10,2)`.
- Only the tile west of the input belt can feed it, so two upstream branches
  must merge before that tile.

## Candidates

| Candidate | Entities | Structure |
|---|---:|---|
| linear | 8 | miner → furnace → belts → input |
| merge_miners | 7 | two miners → merger → one furnace → input |
| split_merge | 15 | miner → splitter → two furnaces → merger → input |

## Formal results

| Candidate | Gears | Ingots | Blocked | Blocked/entity | Gears/entity |
|---|---:|---:|---:|---:|---:|
| linear | 26 | 0 | 695 | 86.9 | 3.250 |
| merge_miners | 26 | 0 | 1217 | 173.9 | 3.714 |
| **split_merge** | **36** | 0 | 3131 | 208.7 | 2.400 |
| random mean | 29.3 | — | — | — | — |

Junction events:

- split_merge: 97 `splitter_routed`, 82 `merger_received`;
- merge_miners: 60 `merger_received`, no splitter;
- linear: no junction events.

## Gates

| Gate | Result |
|---|---|
| H1 fixed downstream | **pass**, identical input/assembler/depot |
| H2 split gain | **pass**, 36 > 26 |
| H3 merge-miner control | **pass**, 36 > 26 |
| H4 ceiling | **pass**, split_merge is best |
| H5 backpressure | **pass**, 3131 > 695 |
| H6 determinism | **pass**, identical hashes |
| H7 reported | pass |

## Interpretation

- **The fixed downstream is the key.** With one assembler and one input tile,
  the two furnaces must merge; split+merge is the only candidate that saturates
  the assembler. Linear underfeeds it, and merge_miners is furnace-limited.
- **The merger is a routing primitive with a throughput consequence here.** It
  adds no machine capacity; it lets two upstream branches share the one allowed
  downstream input.
- **The ceiling is not free.** Split+merge blocks far more (3131 vs 695) and is
  less entity-efficient (2.40 vs 3.25 gears/entity). A task must decide whether
  entity budget or blocking cost matters; this audit reports the trade-off.
- **The v1 action is a macro choice.** Three candidates with deterministic
  rewards are a diagnostic, not a learned benchmark. A table lookup can solve
  the macro choice; the next step is a learned ranker or a free-form control
  task.

## Next

1. Do not freeze a benchmark on three macro candidates.
2. Add a learned topology ranker using `junctions.v1` observations, or a
   free-form control task with a fixed one-assembler downstream and a build
   budget.
3. Keep the entity-efficiency and blocking trade-off in the task card.
4. Pin `JunctionConfig` in replay manifests before any junction task is frozen.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/junction-task/` (ignored)
