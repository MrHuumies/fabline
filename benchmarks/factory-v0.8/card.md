# Benchmark card — factory-v0.8

- **Status:** frozen; fault tier
- **Version:** 0.8.0
- **Package release:** 0.8.0
- **Date:** 2026-11-28
- **World:** `factory-0.1.0` + opt-in stochastic faults/noisy sensors
- **Plan:** `fault-tier-v0.8`
- **Spec:** [`benchmark.toml`](benchmark.toml)
- **Freeze review:** [`freeze-review.md`](freeze-review.md)
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Runner:** `python -m fabline benchmark-v08 --out results/factory-v0.8`
- **Check:** `python -m fabline benchmark-v08 --out results/factory-v0.8 --check-expected benchmarks/factory-v0.8/expected/summary.json`
- **Predecessor:** `factory-v0.6` remains immutable

## What is frozen

Two **independent** fault-tier tasks. They are not a combined leaderboard
score, and neither task mixes layout and belief state.

| Task | Kind | Status | Observation | Actions |
|---|---|---|---|---|
| stochastic-fault-detection | detection/calibration | **standard** | noisy sensor window | predict onset |
| pomdp-maintenance | belief-state control | **challenge** | noisy sensor history | continue/inspect/repair |

The default world hash and frozen v0.1–v0.6 assets are unchanged. The spatial
grammar (`factory-v0.7`) is **not frozen**; it remains a separate diagnostic
candidate and is not part of this benchmark.

## Formal result — stochastic fault detection (0100)

60 episodes; 4,800 samples; 5.0% positive; 48 unique onset ticks.

| Model | Balanced accuracy | ECE |
|---|---:|---:|
| majority | 0.50 | — |
| GBDT | 0.745 | 0.028 |
| MLP | **0.823** | **0.012** |

H1–H5 pass: stochastic onset, detection skill, calibration with skill, hidden
sensor view, unchanged default hash. The task is **standard**.

## Formal result — POMDP maintenance (0101)

20 held-out test seeds (64,000–64,019). Net score = production − inspection and
repair costs − 40 per emergency fault; success is net ≥180.

| Policy | Net | Raw | Success | Faults | Repairs |
|---|---:|---:|---:|---:|---:|
| noop | 78.5 | 184.5 | 0.00 | 2.65 | 0.0 |
| random | 62.8 | 170.0 | 0.00 | 0.35 | 15.2 |
| sensor threshold (0.50) | 134.0 | 202.0 | 0.50 | 0.75 | 7.6 |
| periodic (6) | **176.8** | 218.5 | **0.95** | 0.05 | 8.0 |
| inspect threshold | 87.8 | 189.5 | 0.00 | 2.05 | 2.4 |
| oracle wear (0.60) | 193.5 | 227.0 | 0.95 | 0.05 | 6.3 |
| particle filter (0.45) | 176.0 | 220.5 | 0.60 | 0.45 | 5.3 |
| tabular Q | 131.0 | 201.5 | 0.15 | 0.90 | 6.0 |

Gates:

| Gate | Result |
|---|---|
| H1 hidden view | **pass** |
| H2 seeded replay | **pass** |
| H3 control gain (+10) | **fail**, −0.8 |
| H4 success (≥0.60) | **pass**, 0.60 |
| H5 frozen hash | **pass** |
| H6 cost reported | **pass** |

Oracle gap over the best candidate: **+17.5** net, diagnostic only.

## Why challenge

The task is valid: the hidden-wear oracle beats the best scripted comparator by
+17.5 net, the belief filter succeeds on 0.60 of episodes, and the learned Q does
not leak the hidden state. But the belief filter **ties** clock maintenance
instead of beating it by +10: periodic maintenance earns 176.8/0.95, the
particle filter 176.0/0.60. The filter spends less on planned repairs (5.3 vs
8.0) but pays for more emergency faults (0.45 vs 0.05); the net is a tie.

The learned tabular Q is far below both (131.0/0.15). The task is therefore
frozen as a **challenge**; H3 and H4 are not lowered. The negative result is the
point: under a near-linear wear process and cheap planned maintenance, a clock
policy is a strong baseline. A belief gain needs a harder regime or a better
action rule, and that is a new pre-registration.

## Baselines

- Scripted: noop, random, sensor threshold, periodic maintenance, inspect
  threshold, true-wear oracle.
- Model-based: 400-particle filter over hidden wear and latent wear rate,
  including the telemetry smoothing lag.
- Learned: tabular Q on binned temperature/trend/vibration/action/clock state;
  300 training episodes.
- Validation seeds select the sensor threshold, period, and filter threshold;
  test seeds are held out.

## Caveats

- One target type (furnace), one machine, one fault at a time.
- The latent wear rate is a per-episode uniform draw; it is not observed.
- The 40-point emergency penalty is a task-level cost on top of 60-tick
  downtime; it is part of the net-score contract.
- The inspect action is implemented and revealed exactly, but neither the
  particle filter nor the best scripted policy uses it well. That is an open
  method question, not a hidden-state leak.
- The belief filter is model-based, not learned. The Q result is the learned
  diagnostic.
- The spatial grammar is not part of this freeze.

## Changelog

- 2026-11-28 — fault-tier freeze: detection standard, POMDP maintenance
  challenge; spatial tier remains unfrozen.
