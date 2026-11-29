# factory-v0.11 benchmark specification

- **Status:** frozen; spatial-control tier; **challenge**
- **Version:** 0.11.0
- **Package release:** 0.12.0
- **Date:** 2026-11-29
- **World:** `factory-0.1.0` + opt-in junction layout
- **Plan:** `junction-route-v0.11`
- **Runner:** `python -m fabline benchmark-v11`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.7`–`factory-v0.10` remain immutable

## Purpose

`factory-v0.11` tests **route control** on a shared ore stream. A junction belt
sends ore to a short ingot branch or a longer, higher-value gear branch. The
agent rotates the junction; a seeded branch-price schedule varies the reward.
No new entity physics: the canonical `ROTATE` action is reused.

## Contract

- **Layout:** fixed 16×12 junction. Miner → belt → junction belt.
  - Branch A: belt → furnace → depot (ingots, score 2);
  - Branch B: belt → furnace → belt → assembler → belt → depot (gears,
    score 10).
- **Actions:** route A / route B; the task layer applies `ROTATE` to the
  junction. Both actions are legal.
- **Task score:** delivered ingots × 2 × price_A + delivered gears × 10 ×
  price_B. The world score is reported separately.
- **Prices:** seeded 50-tick blocks; high 3 / low 1. The current prices are
  observed; future blocks are not.
- **Episode:** 500 ticks, 10-tick decisions.
- **Success:** task score ≥700.
- **Determinism:** fixed layout; seeded price schedule; same seed plus actions
  replays observations and task score. Default world hash unchanged.

## Baselines

| Baseline | Rule |
|---|---|
| route_a / route_b | fixed |
| alternate | toggle every decision |
| capacity_aware | route A when the gear furnace/assembler is near full, else B |
| demand_aware | follow the current price signal |
| random | uniform route |
| rollout_oracle | true-state rollout with capacity continuation |
| tabular_q | binned buffers, prices, route, clock; 300 episodes |

## Gates

| Gate | Threshold |
|---|---|
| H1 scripted gain | best scripted ≥ best fixed +10 |
| H2 learned gap | Q ≥ best fixed +10 |
| H3 learned success | Q success ≥0.60 |
| H4 replay | deterministic observations/score |
| H5 frozen hash | default fault-free hash unchanged |
| H6 cost | Q table/training reported |

## Expected result

Formal block, 2026-11-29, seeds 300–309; Q trains on 400–499:

| Policy | Score | Success |
|---|---:|---:|
| route_a | 211.6 | 0.00 |
| route_b | 528.0 | 0.00 |
| alternate | 721.6 | 0.70 |
| capacity_aware | **732.0** | **0.80** |
| demand_aware | 580.4 | 0.10 |
| random | 710.2 | 0.60 |
| rollout_oracle | 752.6 | 0.80 |
| tabular_q | 641.6 | **0.20** |

H1/H2/H4/H5/H6 pass; H3 fails. Frozen as a **challenge**; H3 is not lowered.

Expected-summary check: **0 mismatches**.

## Scope cuts

- No true splitter/merger entity; the junction is a rotatable belt.
- One fixed layout; no random junction grammar or route planner.
- Two actions only; no build/route sequencing.
- No belief state, faults, power, or multi-agent coupling.
- The demand-aware follow-price rule is a negative baseline.

## Version history

- 2026-11-29 — junction-route challenge freeze.
