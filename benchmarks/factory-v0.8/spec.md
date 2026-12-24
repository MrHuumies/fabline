# factory-v0.8 benchmark specification

- **Status:** frozen; fault tier
- **Version:** 0.8.0
- **Package release:** 0.8.0
- **Date:** 2026-11-28
- **World:** `factory-0.1.0` + opt-in stochastic faults/noisy sensors
- **Plan:** `fault-tier-v0.8`
- **Runner:** `python -m fabline benchmark-v08`
- **Expected summary:** [`expected/summary.json`](expected/summary.json)
- **Predecessor:** `factory-v0.6` remains immutable

## Purpose

`factory-v0.8` freezes the two 0.8.0 **stochastic fault** tasks as independent
surfaces. It does not freeze the spatial grammar (`factory-v0.7`), and it does
not mix layout and belief state in one task.

The detection task asks whether a noisy, hidden sensor window carries enough
information to predict a stochastically scheduled onset. The control task asks
whether a policy can infer hidden wear and choose continue/inspect/repair better
than clock or sensor-threshold maintenance.

## Task 1 — stochastic fault detection

- **Task ID:** `factory.fault.stochastic-detect.v1`
- **Kind:** detection/calibration
- **Episodes:** 60, seeds 60,000–60,059.
- **Layout:** 16×8 gear line, 500 ticks, one target furnace.
- **Onset:** one task-layer fault per episode, uniform in [200, 420] ticks;
  latent wear ramps over the preceding 100 ticks. Deterministic world wear is
  disabled.
- **Observation:** 4-frame window of context plus mean/max temperature,
  vibration, and acoustic with Gaussian noise 0.10; no wear or faulted channel.
- **Label:** 1 if the onset is within the next 20 ticks.
- **Baselines:** majority, GBDT, MLP; calibration on the held-out split.
- **Gates:** H1 stochastic onset, H2 balanced accuracy ≥0.60, H3 ECE ≤0.05 with
  skill, H4 hidden view, H5 unchanged default hash.

## Task 2 — POMDP preventive maintenance

- **Task ID:** `factory.fault.pomdp-maintenance.v1`
- **Kind:** belief-state control (challenge)
- **Episode:** 16×8 gear line, 500 ticks, 10-tick decisions; one target furnace.
- **Hidden state:** wear 0–100 and a latent per-episode wear rate in [0.5, 1.5].
  Each active tick adds `Poisson(wear_rate)` wear. The rate is not observed.
- **Fault hazard:** zero below 60% wear; then
  `0.02 * (wear_ratio − 0.60) / 0.40` per tick. One active fault at a time;
  emergency repair takes 60 ticks.
- **Actions:** continue; inspect (cost 1, reveals the true wear ratio for that
  decision); repair (cost 5, starts 10-tick planned maintenance; illegal while
  faulted or already maintained).
- **Observation:** 4-frame window: clock, score, noisy target
  temperature/vibration/acoustic (σ=0.10), crafting, maintenance state,
  last-action one-hot, inspection result, validity. No unconditional wear or
  faulted feature.
- **Net score:** production − inspection costs − repair costs − 40 per emergency
  fault. Success is net ≥180.
- **Baselines:** noop, random, sensor threshold, periodic, inspect threshold,
  true-wear oracle, 400-particle filter, tabular Q (300 episodes).
- **Selection:** validation seeds 63,100–63,119 choose the sensor threshold,
  period, and filter threshold. Test seeds 64,000–64,019 are held out. Q trains
  on 63,200–63,499.
- **Gates:** H1 hidden view, H2 seeded replay, H3 best candidate ≥ best
  threshold +10 net, H4 success ≥0.60, H5 unchanged default hash, H6 cost
  reported.

The particle filter is a **model-based** baseline, not a learned policy. The
tabular Q is the learned diagnostic. The gate uses the best candidate across
both, so the benchmark does not claim a learned-RL success unless Q itself
passes.

## Challenge-tier rule

The POMDP task is frozen as a **challenge** because H3 fails (−0.8 net versus
the +10 gate) while the task validity checks pass: H1/H2/H4/H5/H6 pass and the
true-wear oracle beats the best scripted comparator by +17.5 net. The learned Q
also fails H4 (0.15). H3 and H4 are not lowered. A new belief action rule, a
harder wear/hazard regime, or a larger learned budget is a new pre-registration.

## Scope cuts

- The spatial grammar is a separate frozen tier; `factory-v0.7` is not part of this benchmark.
- One target, one fault at a time; no correlated multi-machine outages.
- No demand stream, layout split, or multi-agent coupling in the fault tier.
- No deep belief RL or POMDP solver in this freeze; the particle filter and
  tabular Q are the registered baselines.
- No post-hoc tuning of hazard, noise, costs, wear-rate range, threshold grid,
  success threshold, or seeds after 0101.

## Version history

- 2026-11-28 — 0.8.0 fault-tier freeze: detection standard, POMDP maintenance
  challenge.
