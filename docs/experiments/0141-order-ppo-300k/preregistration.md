# Experiment 0141 — PPO at 300k on order control

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** deep-RL budget follow-up
- **Task:** `factory.orders.control.v1` (frozen `factory-v0.3` task)
- **Code:** `src/fabline/harness/order_rl.py`
- **CLI:** `python -m fabline order-rl --ppo-steps 300000`
- **Benchmark:** no change; `factory-v0.3` remains frozen
- **Related:** experiments 0092 (10k negative), 0115 (100k negative)

## Question

Does PPO improve enough at a 3x larger budget to beat the 100k boundary? The
100k run reached **247.3 / 1.00**, versus random **243.2**, BC **257.2**, tabular
Q **259.5**, EDF **270.6**, and value **272.5**. The learned gap over random was
+4.0, below the +10 gate, and PPO trailed BC by 9.9. This experiment holds the
architecture, reward, rollout, and seeds fixed and changes only the budget.

## Method

- PPO: 300,000 steps per seed, seeds 0,1,2; rollout 2048, epochs 4, hidden 64,
  learning rate 3e-4 (same harness as 0115).
- BC: 100 episodes (same frozen reference).
- Evaluation: seeds 77000–77004, 5 episodes per seed.
- Baselines: EDF, value, random, tabular Q (100 episodes), BC, PPO.
- Report mean value, 95% CI, success, failures, wasted inventory, switches, and
  cost for every policy; compare descriptively with 10k, 50k, and 100k.

## Gates

| Gate | Threshold |
|---|---|
| H1 learned gap | PPO300k ≥ random +10 |
| H2 learned success | PPO300k success ≥0.80 |
| H3 beats imitation | PPO300k ≥ BC score |
| H4 cost reported | steps, parameters, seconds reported |

These are the same gates as 0115 so the budget comparison is direct.

## Freeze rule

- All gates pass: report a positive budget result; do not change the frozen
  benchmark without a new version.
- H1 or H3 fails: report a negative boundary and close PPO at 300k. Do not tune
  the architecture, reward, rollout, or seeds after the formal block.
- H2 fails: report the success boundary separately.
- H4 failure is a reporting bug; fix and rerun only the missing report.

## Do not

- Tune hyperparameters or select seeds on the evaluation set.
- Change the frozen task or the 100k reference.
- Claim a positive result if PPO only beats random but not BC.
- Freeze a benchmark.
