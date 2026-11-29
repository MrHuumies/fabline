# Experiment 0105 — Junction route control

- **Status:** complete (challenge; frozen in `factory-v0.11`)
- **Date:** 2026-11-29
- **Type:** spatial control, route choice
- **Task:** `factory.spatial.junction-route.v1`
- **Code:** `src/fabline/env/junction_route.py`,
  `src/fabline/harness/junction_route.py`,
  `src/fabline/worlds/factory/generator.py`
- **CLI:** `python -m fabline junction-route`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** [`factory-v0.11`](../../../benchmarks/factory-v0.11/card.md)

## Result in one paragraph

**The junction route task is a valid challenge: scripted routing clears a large
gap, but tabular Q misses the success gate.** Capacity-aware routing scores
**732.0 / 0.80**, alternating **721.6 / 0.70**, and the rollout oracle
**752.6 / 0.80**, versus the best fixed route **528.0 / 0.00**. The learned
tabular Q scores **641.6 / 0.20**: it closes the fixed-route gap but fails H3
(0.60). The task is frozen as a **challenge**; H3 is not lowered. The task is
scripted-easy (random also reaches 0.60) and learned-hard; a larger or better Q
representation is a new pre-registration.

## Setup

- Fixed 16×12 junction: miner → belt → junction.
  - Branch A: belt → furnace → depot (ingots, 2 points).
  - Branch B: belt → furnace → belt → assembler → belt → depot (gears, 10
    points).
- Actions: rotate the junction to route A or B.
- Task score: ingots × 2 × price_A + gears × 10 × price_B.
- Prices: seeded 50-tick blocks, high 3 / low 1.
- 500 ticks, 10-tick decisions; success ≥700.
- Formal test seeds 300–309; Q train seeds 400–499; 300 episodes.

## Results

| Policy | Score | Success | Ingots | Gears |
|---|---:|---:|---:|---:|
| route_a | 211.6 | 0.00 | 54.0 | 0.0 |
| route_b | 528.0 | 0.00 | 0.0 | 26.0 |
| alternate | 721.6 | 0.70 | 54.0 | 25.0 |
| capacity_aware | **732.0** | **0.80** | 52.0 | 26.0 |
| demand_aware | 580.4 | 0.10 | 38.4 | 18.4 |
| random | 710.2 | 0.60 | 51.7 | 24.2 |
| rollout_oracle | 752.6 | 0.80 | 53.1 | 26.0 |
| tabular_q | 641.6 | **0.20** | 54.0 | 21.0 |

## Gates

| Gate | Result |
|---|---|
| H1 scripted gain | pass, +204 |
| H2 learned gap | pass, +113.6 |
| H3 learned success | **fail**, 0.20 |
| H4 replay | pass |
| H5 frozen hash | pass |
| H6 cost | pass |

## Interpretation

- **The route decision is real.** Fixed gear is 528; capacity-aware is 732; the
  oracle is 752.6. The fixed/scripted gap is +204.
- **Capacity is the strong rule.** Demand-following is negative (580.4/0.10);
  the price schedule is not a demand-following success.
- **The task is scripted-easy.** Alternate and random reach 0.70/0.60 success;
  the scripted/oracle gap over fixed is the validity signal.
- **The learned baseline fails H3.** Q closes the fixed gap but succeeds only
  0.20. The Q state/budget is small; a larger or better representation is a new
  pre-registration.
- **No new physics.** The junction is a rotatable belt; default hashes are
  unchanged.

## Freeze outcome

H1/H2/H4/H5/H6 pass, H3 fails. Frozen as a **challenge** in `factory-v0.11`;
H3 is not lowered. `factory-v0.7`–`factory-v0.10` remain unchanged.

## Next

1. A larger or better Q/representation for junction routing is a new
   pre-registration; do not tune 0105.
2. A true splitter/merger entity or random junction grammar is a larger spatial
   mechanic.
3. Keep the spatial and fault tiers independent.

## Artifacts

- Task card: [`../../tasks/junction-route.md`](../../tasks/junction-route.md)
- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/factory-v0.11/` (ignored)
