# Experiment 0107 — Dynamic order arrivals and forecast-aware production

- **Status:** complete (positive; frozen as standard `factory-v0.12`)
- **Date:** 2026-11-29
- **Type:** demand arrival / production control
- **Task:** `factory.orders.arrival.v1`
- **Code:** `src/fabline/env/order_arrival.py`,
  `src/fabline/harness/order_arrival.py`
- **CLI:** `python -m fabline order-arrival`;
  `python -m fabline benchmark-v12`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** [`factory-v0.12`](../../../benchmarks/factory-v0.12/card.md)
- **Related:** RFC 0034, ADR 0048, experiments 0089, 0090, 0091

## Result in one paragraph

**Dynamic arrivals are a valid standard task.** Tabular Q reaches **271.1 /
0.70** fulfilled value, +44.9 over the best fixed recipe (226.2 / 0.60), and
passes all six gates. The schedule-aware oracle is **316.2 / 0.90** and the
forecast-aware scripted policy is **281.7 / 0.80**, so Q is **not** the best
policy: it trails forecast-aware by 10.6 and the oracle by 45.1. The standard
label is based on the registered H1–H3 gates; the learned-policy gap is reported
explicitly. The task is frozen as `factory-v0.12`.

## Setup

- Factory 16×8, 300 ticks, decision interval 10, starter line.
- Five orders: first arrival 0, then every 60 ticks with ±10 jitter; deadline
  20–40 ticks after arrival; quantity 3–8; value 10–25.
- Noisy next-order forecast at 0.7 accuracy; sample accuracy 0.717 on the formal
  seeds.
- Task-layer inventory; on-time delivery earns value; expired units cost half
  value.
- Formal seeds: eval 700–709 (10 fresh); Q train 800–899; 300 episodes.
- Pilot: eval 300–304; Q train 400–499; used for debugging and target
  calibration only.

## Formal results

Forecast accuracy: **0.717** (33 of 46 actionable forecasts; configured 0.7).

| Policy | Value | 95% CI | Net | Failed | Wasted | Switches | Success |
|---|---:|---:|---:|---:|---:|---:|---:|
| always_gear | 116.6 | [65.4, 166.8] | −63.3 | 19.6 | 8.3 | 0.0 | 0.00 |
| always_component | 226.2 | [151.4, 297.7] | 101.1 | 14.4 | 19.1 | 1.0 | 0.60 |
| edf | 231.9 | [213.2, 251.7] | 109.7 | 13.5 | 7.0 | 5.6 | 0.30 |
| value | 231.9 | [213.2, 251.7] | 109.7 | 13.5 | 7.0 | 5.6 | 0.30 |
| forecast_aware | **281.7** | [242.1, 317.3] | 184.3 | 11.1 | 5.9 | 3.8 | **0.80** |
| signal_only | 259.5 | [213.1, 300.0] | 151.1 | 12.4 | 7.6 | 3.2 | 0.70 |
| random | 212.3 | [168.8, 249.1] | 80.2 | 14.6 | 11.2 | 13.9 | 0.50 |
| oracle_schedule | **316.2** | [277.8, 350.3] | 236.1 | 9.1 | 5.0 | 2.8 | **0.90** |
| tabular_q | 271.1 | [220.7, 312.3] | 168.4 | 11.9 | 9.0 | 12.6 | 0.70 |

## Gates

| Gate | Result |
|---|---|
| H1 task validity | **pass**, oracle +90.0 over best fixed |
| H2 learned gap | **pass**, Q +44.9 over best fixed |
| H3 learned success | **pass**, 0.70 ≥ 0.60 |
| H4 replay | pass |
| H5 frozen hash | pass |
| H6 cost reported | pass |

## Interpretation

- **The forecast has a real effect.** Forecast-aware beats EDF by +49.8
  (281.7 vs 231.9); signal-only beats EDF by +27.6. Pre-producing in idle gaps
  is the mechanism.
- **The learned baseline is useful but not dominant.** Q beats the best fixed
  recipe and random, but trails forecast-aware by 10.6 and the oracle by 45.1.
  The task is standard by the registered gates, not because Q is the strongest
  policy.
- **The success target was calibrated, not tuned after the formal block.** At
  250 the pilot oracle reached only 0.40 success, so the target was not
  attainable. The pilot set 230; the formal seeds are fresh.
- **The task adds a new axis.** The frozen order-control task reveals all orders
  at reset; this task tests pre-production under arrival uncertainty.
- **The best fixed recipe already reaches 0.60 success.** The success gate is
  not highly discriminative; the value gap is the stronger signal.

## Freeze

Frozen as `factory-v0.12`, benchmark version 0.12.0, package release 0.13.0.
The expected summary is deterministic; `benchmark-v12 --check-expected` reports
0 mismatches. H3 is not lowered.

## Next

1. Do not tune 0107, the arrivals, deadlines, signal accuracy, or Q state.
2. Order cancellations, price changes, or multi-item BOM demand are a new
   pre-registration.
3. The remaining coverage gaps are root-cause/causal graph recovery, learned
   multi-agent, deep RL, and generative grammar.
4. Keep `factory-v0.7`–`factory-v0.11` and earlier benchmarks unchanged.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/env/order_arrival.py`,
  `src/fabline/harness/order_arrival.py`
- Benchmark: [`benchmarks/factory-v0.12`](../../../benchmarks/factory-v0.12/card.md)
- Raw results: `results/factory-v0.12/` (ignored)
