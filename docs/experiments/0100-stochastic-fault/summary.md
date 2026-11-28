# Experiment 0100 — Stochastic fault detection under noisy sensors

- **Status:** complete (positive; `factory-v0.8` candidate; not frozen)
- **Date:** 2026-11-28
- **Type:** 0.8.0 stochastic faults/POMDP, first slice
- **Task:** `factory.fault.stochastic-detect.v1`
- **Code:** `src/fabline/harness/stochastic_fault.py`,
  `src/fabline/worlds/factory/world.py` (`fail_entity` task hook)
- **CLI:** `python -m fabline stochastic-fault`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; `factory-v0.6` unchanged; `factory-v0.8` candidate

## Result in one paragraph

**Stochastic fault detection is positive and calibrated.** On 60 episodes
(4,800 samples, 5.0% positive, 48 unique onset times), the MLP reaches
**0.823** balanced accuracy with **ECE 0.012**; the GBDT reaches **0.745** with
ECE **0.028**. The observation contains only noisy temperature, vibration, and
acoustic summaries plus context — no wear or faulted channel. H1–H5 pass. This
is the first positive `factory-v0.8` slice; the POMDP maintenance/control task
is next, and no benchmark is frozen yet.

## Setup

- 16×8 gear layout, 500 ticks; one target furnace per episode.
- Onset uniform in [200, 420]; latent wear ramps over the preceding 100 ticks;
  one task-layer `fail_entity` injection per episode.
- Observation: 4-frame window of 10 features (context + mean/max temperature,
  vibration, acoustic); Gaussian noise 0.10 on the six sensor values; no wear
  or faulted channel.
- Label: onset within the next 20 ticks; 5-tick samples.
- Seeds 60,000–60,059; split by seed; 30-tick auto-repair.

## Results

| Model | Balanced accuracy | ECE |
|---|---:|---:|
| majority | 0.50 | — |
| GBDT | 0.745 | 0.028 |
| MLP | **0.823** | **0.012** |

Positive rate 5.0%; 48 unique fault ticks; best model MLP.

## Gates

| Gate | Result |
|---|---|
| H1 stochastic onset | pass (48 unique; 5.0% positive) |
| H2 detection skill | pass, 0.823 |
| H3 calibration | pass, 0.012 |
| H4 hidden view | pass (no wear/faulted) |
| H5 frozen hash | pass (opt-in task; default unchanged) |

## Interpretation

- **Stochastic onset + noisy hidden sensor windows are detectable.** The MLP
  uses the wear-driven temperature/vibration trend; the GBDT is weaker but
  calibrated.
- **The hidden view works.** The model does not see the true wear/fault flag;
  the signal is in the sensor proxies.
- **The task is imbalanced but learnable.** A 5% positive rate still gives
  0.82 balanced accuracy.
- **This is a detection task, not control.** The POMDP maintenance decisions
  (inspect/repair/continue) remain open.
- **No benchmark freeze.** `factory-v0.8` should include the POMDP control
  slice before freezing; the 0.8.0 package release remains pending.

## Next

1. Implement the POMDP maintenance control task: hidden wear, inspect/repair/
   continue actions, belief-state baselines, calibration with skill.
2. Add root-cause prediction if the fault surface supports it.
3. Freeze `factory-v0.8` with the fault tier after the control slice.
4. Do not tune 0100 noise/horizon/window/fault-time range after this block.

## Artifacts

- Task card: [`../../tasks/stochastic-fault-detection.md`](../../tasks/stochastic-fault-detection.md)
- Pre-registration: [`preregistration.md`](preregistration.md)
- RFC 0033 / ADR 0044
- Raw results: `results/stochastic-fault/` (ignored)
