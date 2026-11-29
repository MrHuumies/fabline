# Task card — junction route control

- **Task ID:** `factory.spatial.junction-route.v1`
- **Version:** 0.1.0
- **Status:** frozen in `factory-v0.11`; **challenge**
- **World:** `factory-0.1.0` + opt-in junction layout
- **Owner:** FABLINE
- **Date:** 2026-11-29
- **RFC:** [`0033-0.8.0-spatial-grammar.md`](../rfcs/0033-0.8.0-spatial-grammar.md)
- **ADR:** [`0047-factory-v011-junction-route.md`](../decisions/0047-factory-v011-junction-route.md)
- **Experiment:** [`0105`](../experiments/0105-junction-route/summary.md)
- **Benchmark:** [`factory-v0.11`](../../benchmarks/factory-v0.11/card.md)

## Phenomenon

A shared ore stream feeds a junction belt. Route A sends ore to a short ingot
branch; route B sends ore to a longer, higher-value gear branch. A seeded
branch-price schedule varies the reward. The agent chooses the route to
maximize production value while avoiding branch blockage.

## Contract

- **Layout:** fixed 16×12 junction. Miner → belt → junction. Branch A:
  belt → furnace → depot (ingots). Branch B: belt → furnace → belt →
  assembler → belt → depot (gears).
- **Actions:** route A / route B; the task layer applies `ROTATE` to the
  junction. Both actions are legal.
- **Task score:** ingots × 2 × price_A + gears × 10 × price_B.
- **Prices:** seeded 50-tick blocks; high 3 / low 1; current prices observed,
  future blocks not.
- **Episode:** 500 ticks, 10-tick decisions.
- **Success:** task score ≥700.
- **Determinism:** fixed layout and seeded prices; replay reproduces the task
  score.

## Baselines

| Baseline | Rule |
|---|---|
| route_a / route_b | fixed |
| alternate | toggle every decision |
| capacity_aware | route A when the gear branch is near full |
| demand_aware | follow the current price |
| random | uniform route |
| rollout_oracle | true-state rollout with capacity continuation |
| tabular_q | binned buffers/prices/route/clock; 300 episodes |

## Gates

| Gate | Threshold | Result (0105) |
|---|---|---|
| H1 scripted gain | best scripted ≥ best fixed +10 | **pass**, +204 |
| H2 learned gap | Q ≥ best fixed +10 | **pass**, +113.6 |
| H3 learned success | Q success ≥0.60 | **fail**, 0.20 |
| H4 replay | deterministic | pass |
| H5 frozen hash | unchanged | pass |
| H6 cost | reported | pass |

## Result (0105)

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

Frozen as a **challenge**; H3 is not lowered.

## Caveats

- The task is scripted-easy; random reaches 0.60 success.
- The junction is a rotatable belt, not a true splitter/merger entity.
- The layout is fixed; only the price schedule varies by seed.
- The demand-aware follow-price policy is negative; capacity is the strong rule.
- The Q is small; a larger/better representation is a new pre-registration.

## Changelog

- 2026-11-29 — task card created; frozen in `factory-v0.11`.
