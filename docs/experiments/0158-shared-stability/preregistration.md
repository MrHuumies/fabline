# Experiment 0158 — Shared-bay 40-seed stability block

- **Status:** preregistered
- **Date:** 2026-12-03
- **Type:** multi-agent / stability audit
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** `src/fabline/harness/crew_shared_stability.py`
- **CLI:** `python -m fabline crew-shared-stability`
- **Benchmark:** no change; `factory-v0.6` remains frozen; shared bay is not
  frozen
- **Related:** experiments 0149 (audit), 0154 (slot critic), 0157 (movement),
  scope review ADR 0063

## Question

Are the shared-bay task effect, scripted baselines, slot critic, and learned
movement stable on a fresh 40-seed block? This is the missing stability evidence
for the freeze review; it is not a new method.

## Seeds

First 40 base seeds from 112000 whose full 5-episode windows
(`seed`…`seed+4`) are valid:

`112000–112010`, `112016–112044` (40 bases; 5 episodes each).

## Method

- Scripted baselines: single, greedy, assigned, random.
- Resource diagnostic: the assigned policy with 3 slots.
- Slot critic: 0154 settings (100 teacher episodes, 200 states, GBDT 200).
- Learned movement: 0157 settings (300 teacher episodes, GBDT 200).
- Evaluation: 40 seeds ×5 episodes for each policy.
- No new method or tuning; no factored/assignment/one-shot critic in this block
  (their 5-seed results stand).

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | assigned success ≥0.95 |
| H2 resource effect | 3-slot assigned ≥ 1-slot assigned +10 |
| H3 movement success | learned movement success ≥0.90 |
| H4 movement near parity | movement ≥ 0.90 × assigned score |
| H5 slot critic | slot critic success ≥0.60 and score ≥ random +10 |
| H6 replay/hash | frozen world hash unchanged |
| H7 cost | seed/episode/row counts reported |

## Freeze rule

- All gates pass: the stability block supports a separate freeze review; it does
  **not** freeze automatically.
- H1/H2 fail: task/effect is not stable; no freeze.
- H3/H4 fail: movement result is not stable; no freeze.
- H5 fail: slot critic is not stable; report.
- H6/H7 fail: contract/reporting issue.
- Do not tune seeds, episodes, thresholds, or methods on this block.

## Do not

- Freeze the task from this experiment alone.
- Drop failing seeds or select a favorable subset after the run.
- Retune 0149/0154/0157 on this block.
