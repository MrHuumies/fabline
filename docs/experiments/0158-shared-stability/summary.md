# Experiment 0158 — Shared-bay 40-seed stability block

- **Status:** complete (stable; supports a separate freeze review; no benchmark
  freeze)
- **Date:** 2026-12-03
- **Type:** multi-agent / stability audit
- **Task:** `factory.power.crew-shared-sequential.v1` (Phase 1 diagnostic)
- **Code:** `src/fabline/harness/crew_shared_stability.py`
- **CLI:** `python -m fabline crew-shared-stability`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen; shared bay is not
  frozen
- **Related:** experiments 0149/0154/0157, scope review ADR 0063

## Result in one paragraph

**The shared-bay baselines are stable on a fresh 40-seed block.** Assigned
scores **90.9 / 1.00**, learned movement **88.7 / 1.00** (97.6% of assigned),
the slot critic **87.25 / 1.00**, greedy **81.75 / 1.00**, single crew
**48.9 / 0.73**, and random **0.0**. The 3-slot ceiling is **116.05**, a
**25.15-point** slot gap. All seven stability gates pass. This supports a
separate freeze review; it does not freeze the task.

## Seeds

First 40 base seeds from 112000 whose full 5-episode windows (`seed`…
`seed+4`) are valid:

`112000–112010`, `112016–112044` (40 bases; 5 episodes each).

## Method

- Scripted baselines: single, greedy, assigned, random.
- Resource diagnostic: assigned with 3 slots.
- Slot critic: 0154 settings (100 teacher episodes, 200 states, GBDT 200).
- Learned movement: 0157 settings (300 teacher episodes, GBDT 200).
- Evaluation: 40 seeds ×5 episodes for each policy.
- No new method or tuning.

## Formal results

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| assigned | **90.9** | **1.00** | 5.0 |
| **learned movement** | **88.7** | **1.00** | 5.0 |
| slot critic | 87.25 | 1.00 | 5.0 |
| greedy | 81.75 | 1.00 | 5.0 |
| single crew | 48.9 | 0.73 | 4.4 |
| random | 0.0 | 0.00 | 0.0 |
| 3-slot assigned | **116.05** | **1.00** | 5.0 |

Slot gap: **25.15**.

## Gates

| Gate | Result |
|---|---|
| H1 teacher success | **pass**, 1.00 |
| H2 resource effect | **pass**, +25.15 |
| H3 movement success | **pass**, 1.00 |
| H4 movement near parity | **pass**, 88.7 ≥ 81.8 |
| H5 slot critic | **pass**, 87.25 / 1.00 |
| H6 replay/hash | pass |
| H7 cost | pass, 40 seeds ×5 episodes reported |

`stable = true`; no benchmark freeze.

## Interpretation

- **The task effect is stable on fresh seeds.** The slot gap remains large
  (+25.15), and assigned succeeds on every episode.
- **Learned movement is stable near parity.** 88.7 vs 90.9; 97.6% of assigned,
  with success 1.00.
- **The slot critic is also stable.** 87.25 / 1.00, above greedy.
- **A freeze is closer, but not automatic.** End-to-end control, Phase 2 local
  views, and the expected-summary/runner contract are still missing.
- **No benchmark change.** `factory-v0.6` and the frozen ladder are unchanged.

## Next

1. Re-run the scope review with this stability block.
2. Decide: end-to-end actor-critic, Phase 2 local views, or a Phase 1
   challenge/standard freeze with expected-summary work.
3. Do not freeze without explicit approval.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-shared-stability/` (ignored)
