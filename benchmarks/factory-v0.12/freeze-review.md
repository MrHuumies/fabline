# `factory-v0.12` freeze review

- **Status:** frozen as `factory-v0.12` (demand-arrival tier; order-arrival
  **standard**)
- **Version:** 0.12.0
- **Package release:** 0.13.0
- **Date:** 2026-11-29
- **Scope:** dynamic order arrivals with a noisy next-order forecast
- **Related:** [card](card.md), [spec](spec.md), experiment 0107, RFC 0034,
  ADR 0048
- **Predecessor:** `factory-v0.11` and earlier benchmarks remain immutable

## Decision summary

`factory-v0.12` freezes one **dynamic order-arrival** task:

- five orders arrive over the episode with jitter;
- the agent sees revealed orders, inventory, and a noisy next-order forecast;
- the action is the gear/component recipe;
- success is fulfilled value ≥230.

The formal block passes all six gates. Tabular Q scores **271.1 / 0.70**,
+44.9 over the best fixed recipe (226.2 / 0.60). The forecast-aware scripted
policy scores **281.7 / 0.80**, 10.6 above Q, and the schedule oracle scores
**316.2 / 0.90**. The task is frozen as **standard** because the registered
gates pass; the learned baseline is not the strongest policy and that is
reported explicitly.

## Evidence

Formal runner, 2026-11-29:

```bash
.venv/bin/python -m fabline benchmark-v12 --out results/factory-v0.12
.venv/bin/python -m fabline benchmark-v12 --out results/factory-v0.12 \
  --check-expected benchmarks/factory-v0.12/expected/summary.json
```

The expected-summary check reports **0 mismatches**.

| Policy | Value | Success | Net |
|---|---:|---:|---:|
| always_gear | 116.6 | 0.00 | −63.3 |
| always_component | 226.2 | 0.60 | 101.1 |
| edf | 231.9 | 0.30 | 109.7 |
| value | 231.9 | 0.30 | 109.7 |
| forecast_aware | **281.7** | **0.80** | 184.3 |
| signal_only | 259.5 | 0.70 | 151.1 |
| random | 212.3 | 0.50 | 80.2 |
| oracle_schedule | **316.2** | **0.90** | 236.1 |
| tabular_q | 271.1 | 0.70 | 168.4 |

Gates:

| Gate | Result |
|---|---|
| H1 task validity | pass, +90.0 |
| H2 learned gap | pass, +44.9 |
| H3 learned success | pass, 0.70 |
| H4 replay | pass |
| H5 frozen hash | pass |
| H6 cost | pass |

## Why standard

The oracle clears the best fixed recipe by +90.0, the forecast-aware rule
beats EDF by +49.8, and Q clears the fixed-recipe gap by +44.9 with 0.70
success. The task therefore tests a real demand-signal decision and has a
learned baseline above the fixed floor.

The standard label does **not** mean Q is the best policy. Forecast-aware is
10.6 above Q, and the oracle is 45.1 above Q. The registered H2 comparison is
against the best fixed baseline, as in the pre-registration.

## Calibration note

The pilot first used success value 250. The schedule oracle reached only
0.40 success there, so the target was not attainable; 230 was chosen in the
pilot and frozen before the formal block. The formal seeds (700–709) and Q
training seeds (800–899) are disjoint from the pilot (300–304 / 400–499).

## Freeze gates

- [x] Default world hash and v0.1–v0.11 assets unchanged.
- [x] H1/H2/H3 pass; H4/H5/H6 pass.
- [x] Expected check 0 mismatches.
- [x] Runner/check documented.
- [x] Task card, spec, ADR, RFC, and experiment agree.
- [x] Public/private export matches.
- [ ] Tag-triggered `factory-v0.12` check exists and passes.

## Risks

- Q is below the best scripted policy; the task is standard by gate, not by
  learned dominance.
- The best fixed recipe already reaches 0.60 success; the success gate is not
  highly discriminative.
- The schedule oracle is EDF, not an optimal planner.
- The forecast accuracy is a chosen 0.7 regime; sample accuracy is 0.717.
- One layout and one arrival family; external validity is limited.
- The benchmark version (0.12.0) and package release (0.13.0) differ.
