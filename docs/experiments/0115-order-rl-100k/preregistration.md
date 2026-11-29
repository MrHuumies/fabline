# Experiment 0115 — Larger-budget PPO on order control

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** deep/offline RL budget follow-up
- **Task:** `factory.orders.control.v1` (frozen `factory-v0.3` task)
- **Code:** `src/fabline/harness/order_rl.py`
- **CLI:** `python -m fabline order-rl`
- **Benchmark:** no change; `factory-v0.3` remains frozen
- **Related:** experiment 0092 (10k negative)

## Question

Does PPO close the order-control gap at a 10× larger budget? The frozen 0092
result was **169.0 / 0.44** at 10k steps, below random **243.2 / 0.88**. A 50k
pilot reached **213.7 / 0.64**, better than 10k but still below random. This
experiment tests 100k steps.

## Pilot

- 50k steps, PPO seed 0, eval seeds 77000–77004, BC 100 episodes.
- PPO 213.7 / 0.64; random 243.2 / 1.00; BC 246.9 / 1.00; tabular Q 259.5 /
  1.00; EDF 270.6 / 1.00; value 272.5 / 1.00.
- The 50k pilot is negative on the random+10 and 0.80 success gates.

## Formal method

- PPO: 100,000 steps per seed, seeds 0,1,2; rollout 2048, epochs 4, hidden 64,
  learning rate 3e-4 (existing harness).
- BC: 100 episodes (same as the frozen reference).
- Evaluation: seeds 77000–77004, 5 episodes per seed.
- Baselines: EDF, value, random, tabular Q (100 episodes), BC, PPO.

## Gates

| Gate | Threshold |
|---|---|
| H1 learned gap | PPO100k ≥ random +10 |
| H2 learned success | PPO100k success ≥0.80 |
| H3 beats imitation | PPO100k ≥ BC score |
| H4 cost reported | steps, parameters, seconds reported |

## Freeze rule

- All gates pass: report a positive deep-RL budget result; do not change the
  frozen benchmark without a new version.
- H1–H3 fail: report a negative boundary and close PPO at 100k. Do not tune the
  architecture, reward, rollout, or seeds after the formal block.
- H4 failure is a reporting bug; fix and rerun only the missing report.

## Analysis

- Report mean value, 95% CI, success, failures, wasted inventory, switches, and
  cost for every policy.
- Compare with the 10k and 50k references.
- Negative results go first.
- This is a method experiment, not a new benchmark task.
