# Experiment 0117 — Rollout ranker on twin-line layouts

- **Status:** complete (mixed; no benchmark freeze)
- **Date:** 2026-11-30
- **Type:** multi-agent / learned assignment under layout shift
- **Task:** `factory.power.crew-coordination.v1` (twin-line debug/P2; no frozen benchmark)
- **Code:** `src/fabline/harness/crew_ranker.py`
- **CLI:** `python -m fabline crew-layout-ranker`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** experiments 0046, 0047, 0116

## Result in one paragraph

**The rollout ranker transfers to twin-line layouts on score, but not on
success.** On seeds 9000–9009 it scores **448.0 / 0.60**, equal to the oracle
**448.0 / 0.60**, above greedy **427.0 / 0.50** and nearest **360.0 / 0.60**.
H1 (beats nearest) and H2 (beats greedy) pass, and cost is reported; H3
(success ≥0.85) fails because the oracle itself succeeds on only 0.60 of these
layouts. This is a mixed result: the ranker learns the assignment within the
solvable layouts, but the task's success gate is unattainable on this seed
block. No benchmark freeze.

## Method

- Twin-line 32×16 `random_gear`, random crew B at distance ≥8, success 400,
  power capacity 24.
- Train: 150 layouts, seeds 80000–80149; 1,950 rows.
- Features: warning-time observation + action one-hot.
- Model: HistGradientBoostingRegressor, max_iter 200.
- Evaluation: seeds 9000–9009, one episode each.
- Baselines: nearest, greedy, oracle.

## Formal results

| Policy | Score | 95% CI | Success |
|---|---:|---:|---:|
| parallel_nearest | 360.0 | [223.8, 496.2] | 0.60 |
| parallel_greedy | 427.0 | [361.7, 492.3] | 0.50 |
| **rollout_ranker** | **448.0** | [376.3, 519.7] | **0.60** |
| oracle | 448.0 | [376.3, 519.7] | 0.60 |

## Gates

| Gate | Result |
|---|---|
| H1 beats nearest | **pass**, 448.0 ≥ 370.0 |
| H2 beats greedy | **pass**, 448.0 ≥ 427.0 |
| H3 learned success | **fail**, 0.60 < 0.85 |
| H4 cost reported | pass, 1,950 rows / 150 layouts |

## Interpretation

- **The ranker matches the oracle on score** and beats greedy by +21.0 and
  nearest by +88.0. It finds the high-value assignments within the solvable
  layouts.
- **Success is a layout ceiling.** The oracle succeeds on only 0.60 of these
  seeds, so H3 cannot be met by any policy on this block. The task is not a
  clean learned-control benchmark.
- **No benchmark freeze.** `factory-v0.6` remains unchanged; this is a mixed
  method result. A harder-but-solvable layout/seed block is a new
  pre-registration.
- **The ranker is not general multi-agent intelligence.** It is a one-shot
  assignment ranker with simulator labels; keep the scope caveat.

## Next

1. Do not tune 0117 or lower H3.
2. A layout block with oracle success ≥0.85 would be a new benchmark candidate.
3. The remaining open axes are a solvable harder multi-agent task, generative
   grammar, and hidden-node identity recovery.
4. Keep the frozen ladder unchanged.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/crew_ranker.py`
- Raw results: `results/crew-layout-ranker/` (ignored)
