# Experiment 0107 — Dynamic order arrivals and forecast-aware production

- **Status:** complete; standard `factory-v0.12` frozen
- **Date:** 2026-11-29
- **Type:** demand arrival / production control follow-up
- **Task candidate:** `factory.orders.arrival.v1` (not a frozen benchmark)
- **Code:** `src/fabline/env/order_arrival.py`,
  `src/fabline/harness/order_arrival.py`
- **CLI:** `python -m fabline order-arrival`
- **Benchmark:** [`factory-v0.12`](../../../benchmarks/factory-v0.12/card.md); earlier benchmarks unchanged
- **Related:** RFC 0034, ADR 0048, experiments 0089, 0090, 0091

## Question

Can a policy use a noisy forecast of the next order to pre-produce the right
item, and does a learned policy beat fixed production and the strongest scripted
rules when demand arrives over time? The existing order-control task reveals all
orders at reset; this task tests arrival uncertainty.

## Hypotheses

- The schedule-aware oracle beats the best fixed recipe by ≥10 fulfilled value.
- A forecast-aware scripted policy beats EDF by pre-producing in idle gaps.
- Tabular Q beats the best fixed recipe by ≥10 and reaches 0.60 success at the
  calibrated 230 target.
- If Q fails, the task is a challenge candidate; the success gate is not
  lowered.

## Environment

- Factory 16×8, 300 ticks, decision interval 10, starter line.
- Five orders: first arrival 0, then every 60 ticks with ±10 jitter.
- Deadline 20–40 ticks after arrival; quantity 3–8; value 10–25 per unit.
- Forecast accuracy 0.7 for the next unrevealed order; the forecast is visible
  in observations and info.
- Task-layer inventory receives delivered gear/components. On-time delivery
  earns value; expired units cost half value as a penalty.
- Success: fulfilled value ≥230.
- Actions: gear or component recipe. No new world action.
- Determinism: seeded arrivals, forecasts, and production; replay check.

## Baselines

| Baseline | Rule |
|---|---|
| always_gear / always_component | fixed recipe |
| EDF | earliest active deadline |
| value | remaining value per tick |
| forecast_aware | EDF when urgent, otherwise pre-produce the forecast item to a target inventory |
| signal_only | always follow the forecast |
| random | uniform recipe |
| oracle_schedule | sees the full arrival schedule and follows the earliest deadline |
| tabular_q | binned recipe, clock, deadlines, remaining demand, inventory, forecast, next-arrival |

## Seeds and budgets

- Pilot: eval 300–304; Q train 400–499; 300 episodes. Used for debugging and
  threshold calibration only.
- Formal: eval 700–709 (10 fresh seeds); Q train 800–899; 300 episodes.
- Pilot and formal are disjoint.
- Q uses a fixed training seed 0 and the tabular state above.

## Gates

| Gate | Threshold |
|---|---|
| H1 task validity | oracle ≥ best fixed +10 |
| H2 learned gap | tabular Q ≥ best fixed +10 |
| H3 learned success | Q success ≥0.60 at value 230 |
| H4 replay | same seed/actions reproduce observations and score |
| H5 frozen hash | default fault-free world hash unchanged |
| H6 cost | Q table/training episodes reported |

## Freeze rule

- All gates pass: report a standard dynamic-arrival task. A new benchmark
  version is a separate decision after review.
- H1/H4/H5/H6 pass but H2 or H3 fails: report a challenge; do not lower H3.
- H1 fails: no freeze; the arrival layer is too shallow.
- Do not tune arrivals, deadlines, signal accuracy, success threshold, Q state,
  or seeds after the formal block.

## Analysis

- Report fulfilled value, 95% CI, net value, failed units, wasted inventory,
  switches, and success for every baseline.
- Report forecast accuracy over the formal seeds.
- Report the forecast gain (forecast_aware − EDF), learned retention vs oracle,
  and learned gain over random.
- Negative or mixed results go first.
