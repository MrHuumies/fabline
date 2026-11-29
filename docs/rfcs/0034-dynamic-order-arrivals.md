# RFC 0034 — Dynamic order arrivals and forecast-aware production

- **Status:** accepted; formal 0107 positive; standard `factory-v0.12`
- **Author:** FABLINE
- **Date:** 2026-11-29
- **Related:** [coverage map](../coverage-map.md),
  [order-control task](../tasks/order-control.md), RFC 0030, ADR 0042,
  ADR 0048, experiment 0107
- **Predecessor:** order control (0090) and order planning (0091) are positive;
  the production-mix pilot (0089) was mixed

## Summary

Add an opt-in task layer for **dynamic order arrivals**: orders appear over
time, each with an item, quantity, deadline, and value; the agent sees revealed
orders, a task-layer inventory, and a noisy forecast of the next unrevealed
order. The agent chooses the production recipe each decision. Pre-production
can cover demand before it is revealed, but a wrong forecast wastes capacity and
inventory.

This is a new coverage axis: the frozen order-control task has all orders known
at reset, so it tests allocation, not arrival uncertainty. The new task tests
whether a policy uses a demand signal to prepare for future demand.

## Scope

- Task layer only: no change to `FactoryWorld`, canonical state, the default
  world hash, or the frozen `factory-v0.1`–`factory-v0.11` benchmarks.
- New opt-in `OrderArrivalConfig` and `OrderArrivalEnv`.
- The existing `Order` record gains a default `arrival` field for the task
  layer; the order-control task keeps its behavior.
- Baselines: fixed, EDF, value, forecast-aware, signal-only, random,
  schedule-aware oracle, and tabular Q.
- No new world entity, recipe, or action. The action remains gear/component.

## Task sketch

- Episode: 300 ticks, decisions every 10 ticks.
- Five orders; first arrival at 0, then every 60 ticks with ±10 jitter.
- Deadline 20–40 ticks after arrival; quantity 3–8; value 10–25 per unit.
- The forecast for the next unrevealed order is correct with probability 0.7.
- On-time delivery consumes inventory and earns the order value; an expired
  order loses half its value as a penalty.
- Evaluation success: fulfilled value ≥230.

## Why this is not another order-control variant

Order control chooses between known orders. Here the decision that matters is
what to build **before** the next order is revealed. The forecast signal is
imperfect, so the policy must trade current production against expected future
demand. The frozen order-control task and its expected summary are unchanged.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | schedule-aware oracle ≥ best fixed +10 |
| H2 learned gap | tabular Q ≥ best fixed +10 |
| H3 learned success | Q success ≥0.60 at value 230 |
| H4 replay | same seed/actions reproduce observations and score |
| H5 frozen hash | default world hash unchanged |
| H6 cost | Q table and training episodes reported |

If H1 passes and H2/H3 fail, freeze as a challenge; H3 is not lowered. If H1
fails, no freeze. No post-hoc tuning of arrivals, deadlines, signal accuracy,
threshold, or Q state after the formal block.

## Non-goals

- Stochastic order cancellations, price changes, or multi-item BOM demand.
- A new benchmark version until the formal block is reviewed.
- Changing the frozen order-control or production-mix tasks.
- Claiming human-like demand or market dynamics.
