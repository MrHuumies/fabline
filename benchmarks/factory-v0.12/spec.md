# factory-v0.12 benchmark specification

- **Status:** frozen; demand-arrival tier; **standard**
- **Version:** 0.12.0
- **Package release:** 0.13.0
- **Date:** 2026-11-29
- **World:** `factory-0.1.0` + opt-in order-arrival layer
- **Plan:** `dynamic-order-arrivals-v0.12`
- **Runner:** `python -m fabline benchmark-v12`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.11` and earlier benchmarks remain immutable

## Purpose

`factory-v0.12` tests **dynamic order arrivals**. Orders appear over time; the
agent sees revealed orders, a task-layer inventory, and a noisy forecast of the
next unrevealed order. It chooses the gear/component production recipe. The
decision that matters is what to build before the next order is revealed, not
only how to allocate a known queue.

This is a new coverage axis beside the frozen order-control task, which reveals
all orders at reset.

## Contract

- **Factory:** 16×8, 300 ticks, decision interval 10, starter line.
- **Orders:** five orders; first arrival 0, then every 60 ticks with ±10 jitter.
  Deadline 20–40 ticks after arrival; quantity 3–8; value 10–25 per unit.
- **Forecast:** the next unrevealed order's item is correct with probability
  0.7. The forecast is visible in the observation and `info`.
- **Inventory:** delivered gear/components enter a task-layer inventory.
- **Reward:** fulfilled value minus half-value penalties for expired units.
- **Success:** fulfilled value ≥230.
- **Actions:** gear or component recipe; two actions.
- **Determinism:** seeded arrivals, forecasts, and production. Same seed plus
  actions reproduces observations and value. The default world hash is
  unchanged.

## Baselines

| Baseline | Rule |
|---|---|
| always_gear / always_component | fixed recipe |
| EDF | earliest active deadline |
| value | remaining value per tick |
| forecast_aware | EDF when urgent; otherwise pre-produce forecast item |
| signal_only | follow the forecast |
| random | uniform recipe |
| oracle_schedule | full arrival schedule; earliest deadline |
| tabular_q | binned recipe, clock, deadlines, demand, inventory, forecast |

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | oracle ≥ best fixed +10 |
| H2 learned gap | tabular Q ≥ best fixed +10 |
| H3 learned success | Q success ≥0.60 at value 230 |
| H4 replay | deterministic observations/value |
| H5 frozen hash | default fault-free hash unchanged |
| H6 cost | Q table/training episodes reported |

## Expected result

Formal block, 2026-11-29, seeds 700–709; Q trains on 800–899, 300 episodes.
Forecast accuracy on the formal seeds is 0.717 (33 of 46 actionable forecasts
at configured 0.7).

| Policy | Value | Success | Net | Failed | Wasted | Switches |
|---|---:|---:|---:|---:|---:|---:|
| always_gear | 116.6 | 0.00 | −63.3 | 19.6 | 8.3 | 0.0 |
| always_component | 226.2 | 0.60 | 101.1 | 14.4 | 19.1 | 1.0 |
| edf | 231.9 | 0.30 | 109.7 | 13.5 | 7.0 | 5.6 |
| value | 231.9 | 0.30 | 109.7 | 13.5 | 7.0 | 5.6 |
| forecast_aware | **281.7** | **0.80** | 184.3 | 11.1 | 5.9 | 3.8 |
| signal_only | 259.5 | 0.70 | 151.1 | 12.4 | 7.6 | 3.2 |
| random | 212.3 | 0.50 | 80.2 | 14.6 | 11.2 | 13.9 |
| oracle_schedule | **316.2** | **0.90** | 236.1 | 9.1 | 5.0 | 2.8 |
| tabular_q | 271.1 | 0.70 | 168.4 | 11.9 | 9.0 | 12.6 |

Gates:

| Gate | Result |
|---|---|
| H1 task validity | **pass**, +90.0 over best fixed |
| H2 learned gap | **pass**, +44.9 over best fixed |
| H3 learned success | **pass**, 0.70 ≥ 0.60 |
| H4 replay | pass |
| H5 frozen hash | pass |
| H6 cost reported | pass |

Expected-summary check: **0 mismatches**.

## Scope cuts

- No order cancellations, price changes, or multi-item BOM demand.
- The forecast is a chosen 0.7-accuracy regime, not a tuned result.
- The schedule oracle is EDF with full arrivals, not an optimal planner.
- One factory layout and one arrival schedule family.
- The task layer is not part of canonical world state.
- No new entity, recipe, or action.

## Version history

- 2026-11-29 — dynamic-order-arrival standard freeze.
