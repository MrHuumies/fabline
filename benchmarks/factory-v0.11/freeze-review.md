# `factory-v0.11` freeze review

- **Status:** frozen as `factory-v0.11` (spatial-control tier; junction-route
  **challenge**)
- **Version:** 0.11.0
- **Package release:** 0.12.0
- **Date:** 2026-11-29
- **Scope:** spatial route-control second slice, minimal junction version
- **Related:** [card](card.md), [spec](spec.md), experiment 0105, RFC 0033,
  ADR 0047
- **Predecessor:** `factory-v0.7`–`factory-v0.10` remain immutable

## Decision summary

`factory-v0.11` freezes one **junction-route challenge**:

- a shared ore stream feeds a junction belt;
- route A is a short ingot branch; route B is a longer gear branch;
- a seeded branch-price schedule varies the reward;
- the agent rotates the junction with the existing `ROTATE` action.

The task is valid: capacity-aware routing scores **732.0 / 0.80**, alternate
**721.6 / 0.70**, and the rollout oracle **752.6 / 0.80**, versus the best fixed
route **528.0 / 0.00**. The tabular Q scores **641.6 / 0.20**: it clears the
fixed-route gap but misses the 0.60 success gate. The task is frozen as a
**challenge**; H3 is not lowered.

## Evidence

Formal runner, 2026-11-29:

```bash
.venv/bin/python -m fabline benchmark-v11 --out results/factory-v0.11
.venv/bin/python -m fabline benchmark-v11 --out results/factory-v0.11 \
  --check-expected benchmarks/factory-v0.11/expected/summary.json
```

The expected-summary check reports **0 mismatches**.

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

Gates:

| Gate | Result |
|---|---|
| H1 scripted gain | pass, +204 |
| H2 learned gap | pass, +113.6 |
| H3 learned success | **fail**, 0.20 |
| H4 replay | pass |
| H5 frozen hash | pass |
| H6 cost | pass |

## Why challenge

The task is scripted-easy and learned-hard. Alternating and capacity-aware
rules are strong, and random also reaches 0.60 success. The Q state/budget is
the limiting factor: it closes the fixed-route gap but succeeds on only 0.20 of
episodes. H3 is not lowered; a larger or better representation is a new
pre-registration.

The demand-aware policy is negative (580.4/0.10): following the current price
is worse than capacity-aware routing. Capacity, not price-following, is the
strong rule. This is reported as a negative baseline, not hidden.

## Freeze gates

- [x] Default world hash and v0.1–v0.10 assets unchanged.
- [x] H1 scripted gain and H2 learned gap pass.
- [x] H4/H5/H6 pass; expected check 0 mismatches.
- [x] H3 fails and is reported; challenge label recorded.
- [x] Runner/check documented.
- [x] Task card, spec, ADR, and RFC agree.
- [x] Public/private export matches.
- [x] Tag-triggered `factory-v0.11` check exists and passes.

## Risks

- The task is scripted-easy; random reaches 0.60 success.
- The layout is fixed; the price schedule provides variation but not topology
  variation.
- The junction is a rotatable belt, not a true splitter/merger.
- The Q is small and tabular; a better representation may close H3.
- The demand-aware baseline is negative; do not read the price schedule as a
  demand-following success.
- The benchmark version and package release differ (0.11.0 vs 0.12.0).
