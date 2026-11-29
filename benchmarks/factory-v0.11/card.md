# Benchmark card — factory-v0.11

- **Status:** frozen; spatial-control tier; **challenge**
- **Version:** 0.11.0
- **Package release:** 0.12.0
- **Date:** 2026-11-29
- **World:** `factory-0.1.0` + opt-in junction layout
- **Plan:** `junction-route-v0.11`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-v11 --out results/factory-v0.11`
- **Check:** `python -m fabline benchmark-v11 --out results/factory-v0.11 --check-expected benchmarks/factory-v0.11/expected/summary.json`
- **Predecessor:** `factory-v0.7`–`factory-v0.10` remain immutable

## What is frozen

One **junction route-control** task:

| Task | Kind | Status | Actions | Decisions |
|---|---|---|---|---|
| junction-route | control | **challenge** | route A / route B | 10 ticks |

A shared ore stream feeds a junction belt. Route A sends ore to a short ingot
branch; route B sends ore to a longer, higher-value gear branch. A seeded
branch-price schedule varies the value of each branch. The agent rotates the
junction with the canonical `ROTATE` action; no new entity physics.

## Formal result

10 held-out price seeds (300–309); Q trains on seeds 400–499, 300 episodes.

| Policy | Task score | Success | Ingots | Gears |
|---|---:|---:|---:|---:|
| route_a | 211.6 | 0.00 | 54.0 | 0.0 |
| route_b | 528.0 | 0.00 | 0.0 | 26.0 |
| alternate | 721.6 | 0.70 | 54.0 | 25.0 |
| capacity_aware | **732.0** | **0.80** | 52.0 | 26.0 |
| demand_aware | 580.4 | 0.10 | 38.4 | 18.4 |
| random | 710.2 | 0.60 | 51.7 | 24.2 |
| rollout_oracle | 752.6 | 0.80 | 53.1 | 26.0 |
| tabular_q | 641.6 | 0.20 | 54.0 | 21.0 |

Gates:

| Gate | Result |
|---|---|
| H1 scripted gain | **pass**, +204 over best fixed |
| H2 learned gap | **pass**, +113.6 over best fixed |
| H3 learned success | **fail**, 0.20 < 0.60 |
| H4 replay | pass |
| H5 frozen hash | pass |
| H6 cost reported | pass |

## Why challenge

The task is valid: capacity-aware routing beats the best fixed route by +204,
alternating beats it by +194, and the rollout oracle is +20.6 over the best
scripted policy. The learned tabular Q closes the fixed-route gap but succeeds
on only 0.20 of episodes, below the 0.60 gate. H3 is not lowered.

The task is **scripted-easy and learned-hard**: alternating and capacity-aware
rules are strong, and random also reaches 0.60 success. The Q state/budget is the
limiting factor; a larger or better representation is a new pre-registration.

## Baselines

- Fixed route A/B.
- Alternate every decision.
- Capacity-aware: route A when the gear furnace/assembler is near full.
- Demand-aware: follow the current branch price (negative pilot).
- Random.
- Rollout oracle: true-state rollout with capacity continuation (scripted).
- Tabular Q: binned buffers, prices, route, clock; 300 episodes.

## Caveats

- The junction layout is fixed; the price schedule provides seed variation.
- Only two route actions; no true splitter/merger entity or route planner.
- The task is scripted-easy; the challenge is the learned baseline.
- The demand-aware policy is negative; capacity, not price-following, is the
  strong rule.
- The Q state/budget is small; a better representation is a new pre-registration.
- The expected summary is deterministic and compares all policy metrics; the
  task has no Torch dependency.

## Changelog

- 2026-11-29 — junction-route challenge freeze.
