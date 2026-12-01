# Experiment 0129 — Macro junction throughput ranker feasibility audit

- **Status:** complete (negative for ranker viability; audit complete; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** world task / ranker feasibility audit
- **Task:** `factory.junction.topology.v1` (macro candidate family)
- **Code:** `src/fabline/harness/junction_ranking.py`
- **CLI:** `python -m fabline junction-ranking-audit`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0042, ADR 0056, experiments 0127–0128

## Result in one paragraph

**The macro throughput ranker is not viable.** Across 14 upstream variants of
the fixed-downstream task, the gear label has only **two values: 26 and 36**.
All four linear variants and merge-miners score 26; all nine split+merge
variants score 36. Blocked ticks are genuinely varied — **14 distinct levels
from 695 to 3162** — but a throughput ranker would only learn the topology
family. H2 (gear diversity) fails; the other five audit gates pass, so the audit
itself is complete. No model was trained and no benchmark is frozen.

## Method

- Fixed downstream and rock corridor from 0128.
- 14 candidates:
  - linear with furnace at x = 3, 4, 5, 6 (4);
  - split+merge with east furnace x = 4–6 and south furnace x = 4–6 (9);
  - merge-miners control (1).
- 500 ticks per candidate, default capacities, junctions enabled.
- Labels: delivered gears and blocked ticks.
- No model: this is a label-diversity audit, not a ranker fit.

## Formal results

| Family | Variants | Gears | Blocked range |
|---|---:|---:|---:|
| linear | 4 | 26 | 695–1737 |
| split+merge | 9 | 36 | 2705–3162 |
| merge-miners | 1 | 26 | 1217 |

Gear levels: **[26, 36]**. Blocked levels: **14 distinct** values.

## Gates

| Gate | Result |
|---|---|
| H1 variants valid | **pass**, all 14 run |
| H2 gear diversity | **fail**, only 26/36 |
| H3 blocked diversity | **pass**, 14 distinct levels |
| H4 fixed downstream | **pass**, identical input/assembler/depot |
| H5 determinism | **pass**, identical hashes |
| H6 reported | pass |

`positive = false` (ranker not viable); `audit_complete = true`.

## Interpretation

- **Gear output is family-level at these capacities.** Furnace position and belt
  length change blocking and latency, not steady-state gear count. A learned
  throughput ranker would be a two-class family indicator.
- **Blocked ticks carry the structural signal.** The 14 distinct blocked levels
  reflect path length and backpressure; a backpressure prediction task could be
  non-trivial, but it is a different objective.
- **The macro action space is too shallow for a frozen benchmark.** Do not train
  a ranker on a binary label and call it a method result.
- **Close the macro throughput-ranker line.** The next real task is free-form
  control (fixed downstream, build budget) or a backpressure prediction task
  with a richer label range.

## Next

1. Do not freeze a benchmark on the macro family.
2. Choose between:
   - a free-form control task with a fixed one-assembler downstream and a build
     budget; the agent must construct the split+merge line, not select it;
   - a world-level backpressure prediction task using the rich blocked-tick
     labels.
3. Keep the 0128 scripted ceiling and 0129 negative boundary.
4. Pin `JunctionConfig` in replay manifests before any freeze.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/junction-ranking/` (ignored)
