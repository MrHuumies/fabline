# Experiment 0116 — Rollout-ranked two-crew assignment

- **Status:** complete (positive; method experiment, no benchmark freeze)
- **Date:** 2026-11-30
- **Type:** multi-agent / learned assignment
- **Task:** `factory.power.crew-coordination.v1` (debug/P2; no frozen benchmark)
- **Code:** `src/fabline/harness/crew_ranker.py`
- **CLI:** `python -m fabline crew-ranker`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; `factory-v0.6` and the frozen ladder unchanged
- **Related:** experiments 0042, 0044

## Result in one paragraph

**A rollout-labeled action ranker matches the two-crew oracle.** On the 40-seed
robustness block, the ranker scores **260.0 / 1.00**, versus nearest
**255.5 / 0.975**, greedy **245.0 / 0.925**, and oracle **260.0 / 1.00**. The
existing tabular Q was 225.5 / 0.835. All four gates pass. The task is shallow:
nearest already succeeds on 0.975 and the action space is 16, so this is a
positive method result, **not** a new benchmark.

## Method

- For each train seed, wait for the warning tick, enumerate every legal joint
  assignment, and simulate it to the final score.
- Features: warning-time observation + 16-way action one-hot.
- Model: HistGradientBoostingRegressor, max_iter 200, random_state 0.
- Policy: choose the highest-ranked legal action; wait before warning.
- Formal training: seeds 26000–26149; 147 valid layouts; 1,911 rows.
- Evaluation: seeds 3000–3039, one episode each.

## Formal results

| Policy | Score | 95% CI | Success |
|---|---:|---:|---:|
| parallel_nearest | 255.5 | [246.5, 260.0] | 0.975 |
| parallel_greedy | 245.0 | [229.2, 260.0] | 0.925 |
| **rollout_ranker** | **260.0** | [260.0, 260.0] | **1.000** |
| oracle | 260.0 | [260.0, 260.0] | 1.000 |

## Gates

| Gate | Result |
|---|---|
| H1 learned success | **pass**, 1.000 |
| H2 beats nearest | **pass**, 260.0 ≥ 255.5 |
| H3 oracle parity | **pass**, 260.0 |
| H4 cost reported | pass, 1,911 rows / 147 layouts / GBDT 200 |

## Interpretation

- **The ranker learns the assignment.** It matches the oracle on every one of
  the 40 seeds, including the seeds where nearest and greedy miss.
- **The task is shallow.** Nearest already succeeds on 0.975, greedy on 0.925,
  and the action space is 16. The ranker's perfect score does not make this a
  hard multi-agent benchmark.
- **This is rollout-labeled, not pure RL.** It uses the simulator on train seeds
  only; test seeds are held out. It is a model-based assignment method.
- **No new benchmark.** A harder layout/seed split or partial views would be a
  new pre-registration; do not present this as a general multi-agent result.
- **The pilot held.** Pilot on train 25000–25149 was 260.0/1.00; formal on
  26000–26149 is 260.0/1.00.

## Next

1. Do not tune 0116 or add it to a frozen benchmark.
2. A harder multi-agent assignment task (layout/seed/partial-view split) is a
   new pre-registration.
3. The remaining open axes are a harder multi-agent task, generative grammar,
   and hidden-node identity recovery.
4. Keep `factory-v0.6` and the frozen ladder unchanged.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/crew_ranker.py`
- Raw results: `results/crew-ranker/` (ignored)
