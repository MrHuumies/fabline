# Experiment 0179 — Multi-direction wind training

- **Status:** complete (positive DAgger result with a mixed BC result; no
  benchmark freeze)
- **Date:** 2026-12-05
- **Type:** world #2 / robustness generalization method
- **Task:** `world.drone.random-search.v1` (0173)
- **Code:** `src/fabline/harness/drone_multiwind_search.py`
- **CLI:** `python -m fabline drone-multiwind-search`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0073, experiments 0177–0178

## Result in one paragraph

**Adding diagonal winds improves the diagonal BC result but regresses the
held-out x-axis BC; DAgger recovers both axes.** Multi-direction BC reaches
**0.60** on held-out x-axis winds (down from 0.925 for x-axis-only training) and
**0.475** on the diagonal challenge (up from 0.15). Multi-direction DAgger
reaches **1.00 on both** held-out x-axis and diagonal winds, matching the
teacher. All ten gates pass, including the gated diagonal gates. The BC result
is mixed and is not hidden. No benchmark freeze.

## Method

- Train winds: six x-axis ±0.2/±0.4/±0.6 plus four diagonal ±0.2/±0.4 on
  `(1,1)`.
- Eval winds: `(0.5, 0)`, `(-0.5, 0)`.
- Direction challenge: `(0.3, 0.3)`, `(-0.3, -0.3)`.
- Teacher: wind-aware sweep policy.
- Model: fixed-window GRU, 12 steps, hidden 64, 10 epochs, batch 32, Adam,
  learning rate 1e-3.
- Training: multi-direction BC 5 episodes per wind (50); multi-direction DAgger
  2 rounds ×5 per wind (121,244 rows total); 465.6 s.
- Single-wind reference: `(0.4, 0)`, 20 episodes.
- Evaluation: seeds 110150–110169, one episode per wind.
- Replay: DAgger actions on seed 110150 at `(0.5, 0)` reproduce the final state
  hash.

## Formal results

### Held-out x-axis

| Policy | Score | Success | Collision | Steps |
|---|---:|---:|---:|---:|
| wind-aware teacher | 10.3918 | 1.00 | 0.00 | 492.5 |
| single-wind GRU BC | -0.1277 | 0.00 | 0.50 | 1283.2 |
| multi-direction GRU BC | 6.2614 | **0.60** | 0.00 | 1298.2 |
| **multi-direction GRU DAgger** | **10.3918** | **1.00** | **0.00** | **500.9** |

Per-wind success: `(0.5, 0)` teacher/multi/DAgger = 1.00/0.40/1.00;
`(-0.5, 0)` = 1.00/0.80/1.00.

### Diagonal challenge (gated)

| Policy | Mean success | `(0.3, 0.3)` | `(-0.3, -0.3)` |
|---|---:|---:|---:|
| wind-aware teacher | 1.00 | 1.00 | 1.00 |
| multi-direction GRU BC | 0.475 | 0.55 | 0.40 |
| **multi-direction GRU DAgger** | **1.00** | **1.00** | **1.00** |

Target hidden at reset: **20/20** seeds per eval wind.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher x-axis | teacher ≥0.80 | **pass**, 1.00 |
| H2 multi BC x-axis | multi BC ≥0.50 | **pass**, 0.60 |
| H3 multi DAgger x-axis | DAgger ≥0.90 | **pass**, 1.00 |
| H4 multi beats single | multi BC ≥ single +0.50 | **pass**, +0.60 |
| H5 target hidden at reset | 100% | **pass**, 1.00 |
| H6 replay/hash | exact | **pass** |
| H7 cost | rows/episodes/seconds reported | **pass**, 121,244 rows / 465.6 s |
| H8 challenge teacher | ≥0.80 | **pass**, 1.00 |
| H9 challenge DAgger | ≥0.90 | **pass**, 1.00 |
| H10 challenge DAgger gain | ≥ BC +0.30 | **pass**, +0.525 |

`positive = true`; no benchmark freeze.

## Interpretation

- **Diagonal training helps diagonal BC, but hurts x-axis BC.** Diagonal BC
  rises from 0.15 (0178) to 0.475, while x-axis BC falls from 0.925 to 0.60.
- **DAgger resolves the trade-off.** Multi-direction DAgger reaches 1.00 on both
  axes and both diagonal signs.
- **The result is a method result, not a general robustness claim.** One
  diagonal family, one layout, one fixed-window GRU.
- **Report the BC regression explicitly.** Do not present multi-direction BC as
  a win.
- **No benchmark freeze.**

## Next

1. A true online recurrent policy is 0180; it is negative at the matched
   budget (BC 0.00, DAgger 0.45).
2. Multi-target search or actuator delay is the next content axis.
3. Do not tune the wind set, diagonal family, or DAgger budget on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-random-search.md`](../../tasks/drone-random-search.md)
- Raw results: `results/drone-multidirection-search/` (ignored)
