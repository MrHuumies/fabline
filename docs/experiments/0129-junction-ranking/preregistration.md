# Experiment 0129 — Macro junction throughput ranker feasibility audit

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** world task / ranker feasibility audit
- **Task:** `factory.junction.topology.v1` (macro candidate family)
- **Code:** `src/fabline/harness/junction_ranking.py`
- **CLI:** `python -m fabline junction-ranking-audit`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0042, ADR 0056, experiments 0127–0128

## Question

Does upstream variation within the 0128 fixed-downstream task produce enough
distinct reward levels to support a non-trivial learned throughput ranker? The
ranker is only viable if the gear label has at least three distinct values
across the candidate variants.

## Method

- Fixed downstream and rock corridor from 0128.
- Candidate variants:
  - linear with furnace at x = 3, 4, 5, 6 (4);
  - split+merge with east furnace x = 4–6 and south furnace x = 4–6 (9);
  - merge-miners control (1).
- Run each candidate 500 ticks with junctions enabled.
- Record gears, blocked ticks, entities, and final hash.
- No model is trained; this is a label-diversity audit. If the gear label is
  binary, a ranker would be a family indicator and the macro line is closed.

## Gates

| Gate | Threshold |
|---|---|
| H1 variants valid | no overlaps; every variant runs 500 ticks |
| H2 gear diversity | at least 3 distinct gear labels |
| H3 blocked diversity | at least 3 distinct blocked-tick labels |
| H4 fixed downstream | identical input/assembler/depot in every variant |
| H5 determinism | same variant twice gives the same final hash |
| H6 reported | labels, ranges, and variant counts reported |

`positive` means the ranker is viable; `audit_complete` means the labels were
measured correctly. The expected result is `positive = False` with
`audit_complete = True`.

## Freeze rule

- H2 passes: report a viable label range and proceed to a learned ranker.
- H2 fails: close the macro throughput-ranker line. Do not train a model on a
  binary family label; move to free-form control or a different world-level
  objective.
- H1/H4/H5 fail: fix the audit first.

## Do not

- Tune layouts to create artificial label diversity.
- Train a ranker on a binary label to claim a method result.
- Freeze a benchmark on the macro family.
- Retune 0124–0128.
