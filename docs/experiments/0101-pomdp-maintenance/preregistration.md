# Experiment 0101 — POMDP preventive maintenance

- **Status:** preregistered
- **Date:** 2026-11-28
- **Type:** 0.8.0 stochastic faults/POMDP, control slice
- **Task:** `factory.fault.pomdp-maintenance.v1` (candidate; no benchmark freeze)
- **Code:** `src/fabline/env/pomdp_maintenance.py`,
  `src/fabline/harness/pomdp_maintenance.py`
- **CLI:** `python -m fabline pomdp-maintenance`
- **Benchmark:** `factory-v0.6` unchanged; `factory-v0.8` candidate
- **Related:** RFC 0032, RFC 0033, ADR 0044, experiment 0100

## Question

Can a policy infer **hidden wear** from a noisy sensor window and choose
continue / inspect / repair better than clock-based or sensor-threshold
maintenance? The true wear, the per-episode wear rate, and the active fault
state are not direct observation features; inspection is the only exact read.

## Hypotheses

- **H1 hidden view:** the observation has no unconditional `wear` or
  `faulted` feature; only an explicit inspection result exposes wear.
- **H2 replay:** the same seed plus action sequence reproduces the observations,
  rewards, final score, and fault count.
- **H3 control gain:** the best candidate (particle filter or tabular Q) earns
  at least +10 net score over the best scripted threshold/periodic policy on the
  held-out test seeds.
- **H4 success:** the best candidate reaches a 0.60 success rate at net score
  ≥180.
- **H5 frozen hash:** the default fault-free world hash is unchanged.
- **H6 cost:** particles, Q-table entries, training episodes, and inference
  actions are reported.

## Environment (fixed before the formal block)

- 16×8 gear line, 500 ticks, 10-tick decisions; one target furnace.
- Deterministic world wear is disabled (`wear_per_craft=0`,
  `miner_wear_per_ore=0`). The task layer owns the hidden ramp.
- Hidden wear is 0–100. Each active tick adds
  `Poisson(wear_rate)` wear units. `wear_rate` is latent per episode, uniform
  in [0.5, 1.5], and is not observed.
- Fault hazard per tick: 0 below 60% wear, then
  `0.02 * (wear_ratio - 0.60) / 0.40`. A fault is sampled from a seeded
  generator; at most one active fault. Emergency repair takes 60 ticks.
- Actions:
  - continue (0);
  - inspect (1), cost 1, returns the true wear ratio for that decision;
  - repair (2), cost 5, starts 10-tick planned maintenance; illegal while
    faulted or already in maintenance.
- Observation: 4-frame window. Each frame has clock, score, noisy target
  temperature/vibration/acoustic (Gaussian σ=0.10), crafting, maintenance
  remaining/active, last-action one-hot, inspection result, validity. No
  unconditional wear or faulted channel.
- Net score = production − inspection costs − repair costs − 40 per emergency
  fault. Success is net score ≥180.
- Seeds:
  - design pilot: 62,000–62,019 (used only to calibrate the task regime);
  - validation: 63,100–63,119 (select sensor threshold, period, filter
    threshold);
  - formal test: 64,000–64,019;
  - Q training: 63,200–63,499 (300 episodes).
  The test block is disjoint from the pilot, validation, and training blocks.

## Conditions

| Policy | Rule |
|---|---|
| noop | continue |
| random | uniform legal action |
| sensor threshold | repair when max noisy sensor ≥ threshold; grid selected on validation |
| periodic | repair every N decisions; grid selected on validation |
| inspect threshold | inspect in [0.60, 0.75), repair above 0.75 |
| oracle wear | repair at true wear ≥0.60 (upper bound) |
| particle filter | 400 particles over wear and wear rate; 15/16 temperature-lag model; repair threshold selected on validation |
| tabular Q | binned temperature/trend/vibration/action/clock state; 300 training episodes |

The particle filter is a **model-based belief baseline**, not a learned policy.
The tabular Q is the learned diagnostic. The benchmark gate uses the best
candidate across both, so the task is not labeled a learned-RL success if only
the model-based filter passes.

## Gates

| Gate | Threshold |
|---|---|
| H1 hidden view | no unconditional wear/faulted feature |
| H2 replay | exact observation/reward/score/fault replay |
| H3 control gain | best candidate ≥ best threshold +10 net |
| H4 success | best candidate success ≥0.60 at net ≥180 |
| H5 frozen hash | default fault-free hash unchanged |
| H6 cost | particles/table/training/inference reported |

Task-validity diagnostic: the true-wear oracle should beat the best threshold by
at least +10 net. If H1/H2 fail, do not freeze. If H1/H2 and the oracle
diagnostic pass but H3 or H4 fails, freeze as a **challenge** task if the
failure is a learned-baseline limitation; do not lower H4. If the model-based
filter also fails, report negative and do not freeze.

## Analysis

- Report mean net and raw score with 95% bootstrap CIs, success, faults,
  planned repairs, inspections, and per-seed net scores.
- Report the selected validation hyperparameters and held-out test metrics.
- Report particle-filter risk calibration (Brier, ECE, NLL) as a diagnostic;
  calibration is not claimed unless a skill gate is also met.
- Report Q table size and training seconds; exclude timing from the frozen
  expected summary.
- Negative or mixed results go first in the summary.

## Freeze rule

- H1–H6 pass: candidate `factory-v0.8` control task; combine with 0100
  detection for the fault tier.
- H1/H2 pass, H3 or H4 fails: challenge tier if the oracle diagnostic is
  positive; no gate is lowered.
- H1/H2 fail: not frozen.
- No post-hoc tuning of hazard, noise, costs, wear-rate range, threshold grid,
  success threshold, or seeds after this block.

## Artifacts

- Task card: `docs/tasks/pomdp-maintenance.md`
- Raw results: `results/pomdp-maintenance/` (ignored)
