# Experiment 0115 — Larger-budget PPO on order control

- **Status:** complete (negative; PPO line closed at 100k)
- **Date:** 2026-11-30
- **Type:** deep/offline RL budget follow-up
- **Task:** `factory.orders.control.v1` (frozen `factory-v0.3` task)
- **Code:** `src/fabline/harness/order_rl.py`
- **CLI:** `python -m fabline order-rl`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; `factory-v0.3` remains frozen
- **Related:** experiment 0092 (10k negative)

## Result in one paragraph

**A 10× PPO budget does not close the order-control gap.** PPO100k reaches
**247.3 / 1.00**, versus random **243.2 / 1.00**, BC **257.2 / 1.00**, tabular
Q **259.5 / 1.00**, EDF **270.6**, and value **272.5**. The learned gap over
random is **+4.0**, below the +10 gate, and PPO trails BC by 9.9. H1 and H3 fail;
H2 (success) and H4 (cost) pass. PPO is closed at 100k. A different objective,
architecture, or reward remains a new pre-registration; do not tune this one.

## Setup

- Frozen order-control task: 16×8, 300 ticks, 10-tick decisions, 4 orders,
  seed offsets, success value 160.
- PPO: 100,000 steps per seed, seeds 0,1,2; rollout 2048, epochs 4, hidden 64,
  learning rate 3e-4.
- BC: 100 episodes.
- Evaluation: seeds 77000–77004, 5 episodes per seed.
- Cost: 100k samples, 1,283 parameters, 50.2 s per PPO seed.

## Formal results

| Policy | Value | 95% CI | Success |
|---|---:|---:|---:|
| EDF | 270.6 | [249.6, 292.9] | 1.00 |
| value | **272.5** | [247.8, 294.8] | 1.00 |
| tabular Q | 259.5 | [239.3, 281.0] | 1.00 |
| BC | 257.2 | [235.7, 276.5] | 1.00 |
| **PPO100k** | **247.3** | [236.9, 258.1] | **1.00** |
| random | 243.2 | [225.3, 260.3] | 1.00 |

## Gates

| Gate | Result |
|---|---|
| H1 learned gap | **fail**, +4.0 vs random +10 |
| H2 learned success | **pass**, 1.00 |
| H3 beats imitation | **fail**, 247.3 < BC 257.2 |
| H4 cost reported | pass, 100k steps / 1,283 parameters / 50.2 s |

## Interpretation

- **The budget helps but does not close the gap.** PPO improves from 169.0
  (10k) to 213.7 (50k pilot) to 247.3 (100k), but random is 243.2 and BC/Q/EDF
  are higher.
- **Success is not the bottleneck at 100k.** PPO succeeds on every episode, but
  its value is only +4 over random; it is not producing the high-value schedule.
- **The 50k pilot was pessimistic on success.** 50k was 213.7 / 0.64; 100k is
  247.3 / 1.00. The value gate is still the binding one.
- **PPO is closed at 100k.** Do not tune the architecture, reward, rollout, or
  seeds. A different objective or representation is a new pre-registration.
- **No benchmark change.** `factory-v0.3` remains frozen; this is a method
  boundary, not a new task.

## Next

1. Do not tune 0115 or rerun 100k with different seeds.
2. A different deep-RL objective/architecture is a new pre-registration.
3. The remaining open axes are learned multi-agent methods (joint BC closed),
   generative grammar (needs richer content), and hidden-node identity recovery.
4. Keep the frozen benchmark ladder unchanged.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/order_rl.py`
- Raw results: `results/order-rl-100k/` (ignored)
