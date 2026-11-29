# Benchmark card — factory-v0.12

- **Status:** frozen; demand-arrival tier; **standard**
- **Version:** 0.12.0
- **Package release:** 0.13.0
- **Date:** 2026-11-29
- **World:** `factory-0.1.0` + opt-in order-arrival layer
- **Plan:** `dynamic-order-arrivals-v0.12`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-v12 --out results/factory-v0.12`
- **Check:** `python -m fabline benchmark-v12 --out results/factory-v0.12 --check-expected benchmarks/factory-v0.12/expected/summary.json`
- **Predecessor:** `factory-v0.11` and earlier benchmarks remain immutable

## What is frozen

One **dynamic order-arrival** task:

| Task | Kind | Status | Actions | Decisions |
|---|---|---|---|---|
| order-arrival | demand/control | **standard** | gear / component | 10 ticks |

Five orders arrive over a 300-tick episode. Each order has an item, quantity,
deadline, and value. The agent sees revealed orders, inventory, and a noisy
forecast of the next order. It chooses the production recipe. Pre-production
can cover future demand; a wrong forecast wastes capacity and inventory.

## Formal result

10 held-out seeds (700–709); Q trains on 800–899, 300 episodes. Forecast
accuracy on the formal seeds is 0.717 (33 of 46 actionable forecasts at the
configured 0.7).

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
| H3 learned success | **pass**, 0.70 |
| H4 replay | pass |
| H5 frozen hash | pass |
| H6 cost reported | pass |

## Why standard

All six gates pass. The task is valid: the schedule oracle beats the best fixed
recipe by +90.0, and the noisy forecast has a real effect (forecast-aware 281.7
vs EDF 231.9, +49.8; signal-only 259.5). Tabular Q clears the fixed-recipe gap
by +44.9 and succeeds on 0.70 of episodes.

The learned baseline is **not** the best policy: forecast-aware scores 281.7 /
0.80, 10.6 above Q, and the oracle is 316.2 / 0.90. The standard label is based
on the registered gates (best fixed baseline, not the best scripted policy).
This is reported, not hidden.

## Baselines

- Fixed gear/component.
- EDF and value-per-tick scripted rules.
- Forecast-aware: EDF when urgent, otherwise pre-produce the forecast item.
- Signal-only: always follow the forecast.
- Random.
- Schedule-aware oracle (full arrivals, EDF).
- Tabular Q: binned recipe, clock, deadlines, remaining demand, inventory,
  forecast, next arrival; 300 episodes.

## Caveats

- The success target 230 was calibrated in the pilot after 250 made the schedule
  oracle fail; the formal seeds are fresh and the target was frozen before the
  formal block.
- The forecast is a chosen 0.7-accuracy regime, not a tuned result.
- The schedule oracle is EDF with full arrivals, not an optimal planner.
- One layout and one arrival family; no cancellations, price changes, or
  multi-item BOM demand.
- Q is below the best scripted policy even though it passes the registered
  gates; do not present it as the strongest policy.
- The task layer is not canonical world state.
- The expected summary is deterministic and compares all policy metrics; the
  task has no Torch dependency.

## Changelog

- 2026-11-29 — dynamic-order-arrival standard freeze.
