# Experiment 0149 — Sequential three-crew shared repair bay

- **Status:** complete (positive task audit; no learned baseline; no benchmark
  freeze)
- **Date:** 2026-12-02
- **Type:** multi-agent / shared-resource task audit
- **Task:** `factory.power.crew-shared-sequential.v1` (new diagnostic; no frozen
  benchmark)
- **Code:** `src/fabline/env/crew_shared_sequential.py`,
  `src/fabline/harness/crew_shared_sequential.py`
- **CLI:** `python -m fabline crew-shared-sequential`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen
- **Related:** RFC 0043, ADR 0062, experiments 0142/0143/0148

## Result in one paragraph

**The sequential shared repair bay is a valid, solvable, resource-sensitive
task.** On seeds 110150–110154, five episodes each, assigned scores **84.4 /
1.00**, greedy **70.4 / 1.00**, single crew **26.8 / 0.28**, and random **0.0**.
Removing the shared constraint (3 slots) raises assigned to **126.8 / 1.00**,
a **42.4-point** slot gap. H1–H5 pass; `positive = true`; `control = false`.
No learned baseline has been run, and the task is not frozen.

## Method

- 32×32 gear layout; 3 crews, 5 failed targets, 600 ticks.
- Decision interval 10; repair ticks 6; one shared repair slot.
- Joint action `6^3 = 216`; actions with more than one repair are masked.
- Observation: 35 features (tick, score, 3 positions, per-target failed state,
  distances from all 3 crews, progress, repaired fraction, budget).
- Baselines: noop, single, greedy, assigned, random.
- Resource diagnostic: the best scripted policy with 3 slots.
- Evaluation: 5 seeds, 5 episodes each; frozen world hash unchanged.

## Formal results

| Policy | Score | 95% CI | Success | Repairs |
|---|---:|---:|---:|---:|
| assigned | **84.4** | — | **1.00** | 5.0 |
| greedy | 70.4 | — | 1.00 | 5.0 |
| single crew | 26.8 | — | 0.28 | 3.6 |
| random | 0.0 | — | 0.00 | 0.04 |
| 3-slot assigned | **126.8** | — | **1.00** | 5.0 |

Slot gap: **42.4**.

## Gates

| Gate | Result |
|---|---|
| H1 coordination | **pass**, +57.6 over single |
| H2 scripted success | **pass**, 1.00 |
| H3 slot pressure | **pass**, +42.4 |
| H4 replay | pass, frozen hash unchanged |
| H5 cost | pass, seeds/episodes/slots reported |

`positive = true`; `control = false`; no benchmark freeze.

## Interpretation

- **The shared slot is a real constraint.** Removing it is worth 42.4 points at
  the same seeds and policies.
- **The task is solvable by scripted control.** Assigned and greedy both repair
  all five targets; single crew does not.
- **The task is not a control.** H1–H3 pass with a large resource gap, unlike
  the one-shot shared-kit pilot (0148).
- **No learned baseline yet.** A joint/factored BC or CTDE policy is the next
  method slice; do not assume the 0114 joint-BC negative transfers.
- **No benchmark change.** `factory-v0.6` and the frozen ladder are unchanged.

## Next

1. A learned baseline on Phase 1 is a new pre-registration.
2. Phase 2 local views/report channel is a separate scope decision.
3. A freeze decision requires a separate review.
4. Keep `factory-v0.6` frozen.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-shared-sequential/` (ignored)
