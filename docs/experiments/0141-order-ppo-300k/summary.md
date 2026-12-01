# Experiment 0141 — PPO at 300k on order control

- **Status:** complete (positive under gates; shallow; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** deep-RL budget follow-up
- **Task:** `factory.orders.control.v1` (frozen `factory-v0.3` task)
- **Code:** `src/fabline/harness/order_rl.py`
- **CLI:** `python -m fabline order-rl --ppo-steps 300000`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.3` remains frozen
- **Related:** experiments 0092 (10k negative), 0115 (100k negative)

## Result in one paragraph

**The 300k budget passes all four pre-registered gates, but the result is shallow
and not a solved deep-RL result.** PPO300k reaches **259.45 / 1.00**, beating
random by **+16.21** and BC by **+2.33**; it still trails scripted value
(**272.52**) by 13.07 and EDF (**270.64**) by 11.19, and ties tabular Q
(**259.52**, -0.07). The BC win is inside the confidence interval and should not
be read as a robust imitation win. H1–H4 pass. **No benchmark freeze.**

## Setup

- Frozen order-control task: 16×8, 300 ticks, 10-tick decisions, 4 orders,
  success value 160.
- PPO: 300,000 steps per seed, seeds 0,1,2; rollout 2048, epochs 4, hidden 64,
  learning rate 3e-4 (same as 0115).
- BC: 100 episodes.
- Evaluation: seeds 77000–77004, 5 episodes per seed.
- Cost: 300k samples per seed, 1,283 parameters, 159.8 s per PPO seed (mean).

## Formal results

| Policy | Value | 95% CI | Success |
|---|---:|---:|---:|
| value | **272.52** | [247.8, 294.8] | 1.00 |
| EDF | 270.64 | [249.6, 292.9] | 1.00 |
| tabular Q | 259.52 | [239.3, 281.0] | 1.00 |
| **PPO300k** | **259.45** | [250.4, 269.4] | **1.00** |
| BC | 257.12 | [237.9, 274.9] | 1.00 |
| random | 243.24 | [225.3, 260.3] | 1.00 |

Budget trend: 10k **169.0 / 0.44** → 50k **213.7 / 0.64** → 100k
**247.3 / 1.00** → 300k **259.45 / 1.00**.

### Secondary metrics

| Policy | Failed | Wasted | Switches |
|---|---:|---:|---:|
| value | 4.56 | 4.40 | 8.00 |
| EDF | 4.92 | 4.04 | 2.80 |
| tabular Q | 5.16 | 6.88 | 13.68 |
| PPO300k | 5.27 | 7.01 | 3.45 |
| BC | 5.68 | 4.96 | 5.12 |
| random | 6.36 | 8.80 | 14.68 |

PPO switches less than BC/Q/random but wastes more inventory than BC/EDF/value.

## Gates

| Gate | Result |
|---|---|
| H1 learned gap | **pass**, +16.21 vs random +10 |
| H2 learned success | **pass**, 1.00 ≥ 0.80 |
| H3 beats imitation | **pass**, 259.45 ≥ BC 257.12 (+2.33) |
| H4 cost reported | pass, 300k steps / 1,283 parameters / 159.8 s |

`standard = false`; no benchmark freeze.

## Interpretation

- **The 100k boundary is crossed, but not decisively.** PPO gains +12.2 over
  100k and now beats BC, but the 95% CI overlaps BC heavily and still sits below
  the scripted value/EDF policies.
- **Budget is not the only bottleneck.** Value and EDF remain 11–13 points
  higher with far less wasted inventory; PPO is not the strongest policy.
- **Tabular Q is effectively tied.** 259.45 vs 259.52 (-0.07) suggests the
  learned policy has reached the same plateau, not a new representation.
- **Do not extend the budget again.** A 1M run or a new objective is a separate
  pre-registration; this one is recorded at 300k.
- **No benchmark change.** `factory-v0.3` remains frozen.

## Next

1. Do not tune the architecture, reward, rollout, seeds, or budget on this task.
2. Move to the remaining open axis: learned multi-agent policies with a
   harder-but-solvable coordination task.
3. Keep the 10k/50k/100k/300k trend as the deep-RL budget record.
4. Do not freeze without a separate decision.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/order-rl-300k/` (ignored)
