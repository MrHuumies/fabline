# Task card — dynamic order arrivals

- **Task ID:** `factory.orders.arrival.v1`
- **Version:** 0.1.0
- **Status:** frozen standard in `factory-v0.12` (experiment 0107)
- **World:** factory-0.1.0 + opt-in production/inventory layer
- **Owner:** FABLINE
- **Date:** 2026-11-29

## Phenomenon

Orders arrive over time with item, quantity, deadline, and value. The agent
chooses the production recipe while only some orders are revealed, and receives
a noisy forecast of the next order. Pre-production can cover future demand, but
a wrong forecast ties up inventory and capacity.

## Contract

- **Observation:** production view + active orders, remaining demand, nearest
  deadline, fulfilled value, failures, inventory, next arrival, forecast item.
- **Action:** gear or component recipe (two actions).
- **Orders:** seeded arrivals at 0, 60, 120, 180, 240 ticks with ±10 jitter;
  deadline 20–40 ticks after arrival; quantity 3–8; value 10–25 per unit.
- **Forecast:** next unrevealed item is correct with probability 0.7.
- **Inventory:** delivered gear/components enter a task-layer inventory.
- **Reward:** fulfilled value minus half-value penalties for expired units.
- **Episode:** 300 ticks; decision interval 10.
- **Success:** fulfilled value ≥230.
- **Determinism:** same seed plus actions reproduces observations and value.

## Baselines

| Baseline | Rule |
|---|---|
| always_gear | fixed |
| always_component | fixed |
| EDF | earliest active deadline |
| value | remaining value per tick |
| forecast_aware | EDF when urgent; otherwise pre-produce forecast item |
| signal_only | follow forecast |
| random | uniform |
| oracle_schedule | full arrival schedule |
| tabular_q | binned state, 300 episodes |

## Metrics

Fulfilled value (primary), net value, failed units, wasted inventory, switches,
success rate, forecast accuracy, and 95% bootstrap CI.

## Known pitfalls

- The oracle is schedule-aware EDF, not an optimal planner.
- The forecast is a chosen 0.7-accuracy regime, not tuned.
- The success target was calibrated in the pilot so the oracle clears it; the
  formal seeds are fresh.
- The task layer is not part of canonical world state; it is an evaluation
  wrapper.
- Order cancellations, price changes, and multi-item BOM demand are out of
  scope.

## Version

`factory.orders.arrival.v1` / 0.1.0; frozen in `factory-v0.12`.
