# Task card — POMDP preventive maintenance under hidden wear

- **Task ID:** `factory.fault.pomdp-maintenance.v1`
- **Version:** 0.1.0
- **Status:** frozen in `factory-v0.8`; **challenge tier**
- **World:** `factory-0.1.0` + opt-in stochastic faults/noisy sensors
- **Owner:** FABLINE
- **Date:** 2026-11-28
- **RFC:** [`0032-uncertain-repair.md`](../rfcs/0032-uncertain-repair.md)
- **ADR:** [`0044-0.8.0-scope.md`](../decisions/0044-0.8.0-scope.md)
- **Experiment:** [`0101`](../experiments/0101-pomdp-maintenance/summary.md)
- **Benchmark:** [`factory-v0.8`](../../benchmarks/factory-v0.8/card.md)

## Phenomenon

A machine accumulates hidden wear and fails stochastically. The wear rate is
latent per episode; sensors are noisy; an active fault forces a long emergency
repair. The agent chooses continue, inspect, or repair. Inspect is the only
exact read of wear. The task tests belief-state estimation, calibration, and
preventive control against clock and sensor-threshold maintenance.

## Contract

- **Observation:** 4-frame window with clock, score, noisy target
  temperature/vibration/acoustic (Gaussian σ=0.10), crafting, maintenance
  state, last-action one-hot, inspection result, and validity. No unconditional
  wear or faulted feature.
- **Actions:** continue (0); inspect (1), cost 1, reveals the true wear ratio;
  repair (2), cost 5, starts 10-tick planned maintenance; repair is illegal
  while faulted or already maintained.
- **Hidden state:** wear 0–100 and a per-episode wear rate in [0.5, 1.5]. Each
  active tick adds `Poisson(wear_rate)` wear. The rate is not observed.
- **Fault hazard:** zero below 60% wear; then
  `0.02 * (wear_ratio − 0.60) / 0.40` per tick. One active fault at a time;
  emergency repair takes 60 ticks.
- **Net score:** production − inspection costs − repair costs − 40 per
  emergency fault. Success is net ≥180.
- **Episode:** 16×8 gear line, 500 ticks, 10-tick decisions; one target furnace.
- **Determinism:** seeded wear, hazard, and sensor noise; same seed plus actions
  replays the observation, reward, score, and fault count. The default
  fault-free world hash is unchanged.
- **Split:** validation 63,100–63,119 selects the scripted threshold, period,
  and filter threshold; test 64,000–64,019 is held out; Q trains on
  63,200–63,499.

## Baselines

| Baseline | Rule |
|---|---|
| noop | continue |
| random | uniform legal action |
| sensor threshold | repair when max noisy sensor ≥ threshold |
| periodic | repair every N decisions |
| inspect threshold | inspect in a sensor band, repair above it |
| oracle wear | repair at true wear ≥0.60 (upper bound) |
| particle filter | 400 particles over wear and wear rate; 15/16 telemetry-lag model; repair threshold from validation |
| tabular Q | binned temperature/trend/vibration/action/clock state; 300 episodes |

The particle filter is a model-based belief baseline. The tabular Q is the
learned diagnostic. The gate uses the best candidate across both.

## Gates

| Gate | Threshold | Result (0101) |
|---|---|---|
| H1 hidden view | no unconditional wear/faulted feature | pass |
| H2 replay | exact seeded replay | pass |
| H3 control gain | best candidate ≥ best threshold +10 net | **fail**, −0.8 |
| H4 success | best candidate success ≥0.60 | pass, 0.60 |
| H5 frozen hash | default fault-free hash unchanged | pass |
| H6 cost | particles/table/training reported | pass |

## Result (0101)

20 test seeds; net success ≥180:

| Policy | Net | Success | Faults | Repairs |
|---|---:|---:|---:|---:|
| periodic (6) | **176.8** | **0.95** | 0.05 | 8.0 |
| particle filter (0.45) | 176.0 | 0.60 | 0.45 | 5.3 |
| oracle wear (0.60) | 193.5 | 0.95 | 0.05 | 6.3 |
| sensor threshold (0.50) | 134.0 | 0.50 | 0.75 | 7.6 |
| tabular Q | 131.0 | 0.15 | 0.90 | 6.0 |

The belief filter ties clock maintenance; the learned Q is far below. The
oracle gap is +17.5 net. Frozen as a **challenge**; H3/H4 are not lowered.

## Caveats

- One target, one fault at a time; no correlated outages.
- The latent wear rate is a task-layer draw, not an observed load signal.
- The 40-point emergency penalty is part of the net-score contract on top of
  60-tick downtime.
- The inspect action is implemented exactly but neither the filter nor the
  best scripted policy uses it well; this is an open method question.
- The particle filter is model-based; the learned Q result is the learned
  diagnostic.
- The spatial grammar is a separate tier and is not frozen here.

## Changelog

- 2026-11-26 — design card created.
- 2026-11-28 — deferred to 0.8.0; 0.7.0 is deterministic sequential crews.
- 2026-11-28 — 0101 formal block; frozen as a `factory-v0.8` challenge.
