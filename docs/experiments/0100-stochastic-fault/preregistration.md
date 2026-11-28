# Experiment 0100 — Stochastic fault detection under noisy sensors

- **Status:** preregistered
- **Date:** 2026-11-28
- **Type:** 0.8.0 stochastic faults/POMDP, first slice
- **Task:** `factory.fault.stochastic-detect.v1` (candidate; no benchmark freeze)
- **Code:** `src/fabline/harness/stochastic_fault.py`,
  `src/fabline/worlds/factory/world.py` (`fail_entity` task hook)
- **CLI:** `python -m fabline stochastic-fault`
- **Benchmark:** none; `factory-v0.6` unchanged; `factory-v0.8` candidate
- **Related:** RFC 0033, ADR 0044, fault-calibration 0078/0084

## Question

Can a model detect a **stochastically scheduled** machine fault within a
20-tick horizon from a noisy, hidden sensor window, and is the detector
calibrated? The true wear/fault state is not in the observation; only noisy
temperature, vibration, and acoustic summaries plus context are visible.

## Hypotheses

- The onset is stochastic across episodes (uniform 200–420 ticks), not a fixed
  wear threshold.
- A GBDT/MLP on a 4-frame noisy sensor window has detection skill
  (balanced accuracy ≥0.60).
- The best-skill model is calibrated (ECE ≤0.05).
- The sensor view excludes `wear` and `faulted`; the default world hash is
  unchanged.

## Environment

- 16×8 gear layout, 500 ticks, 10-tick decisions;
- one target furnace, selected deterministically;
- fault time uniform in [200, 420]; latent wear ramps from
  `fault_tick - 100` to the threshold;
- task-layer `fail_entity` injects the onset; deterministic wear is disabled
  (`wear_per_craft=0`, `miner_wear_per_ore=0`);
- observation: 4-frame window of `[tick, score, machine_count, blocked,
  mean_temp, max_temp, mean_vibration, max_vibration, mean_acoustic,
  max_acoustic]`, with Gaussian noise 0.10 on the six sensor values;
- label: 1 if `tick < fault_tick <= tick + 20`;
- 5-tick samples; 30-tick auto-repair; 60 episodes, seeds 60000–60059;
- split by seed (`assign_split`).

## Conditions

| Model | Input |
|---|---|
| majority | base rate |
| GBDT | 40-feature sensor window |
| MLP | 40-feature sensor window |

Calibration is evaluated on the held-out test split (10 bins).

## Gates

| Gate | Threshold |
|---|---|
| H1 stochastic onset | >1 unique fault time; positive rate 0.5–50% |
| H2 detection skill | best GBDT/MLP balanced accuracy ≥0.60 |
| H3 calibration | best-skill model ECE ≤0.05 |
| H4 hidden view | no wear/faulted channel in the observation |
| H5 frozen hash | default world hash unchanged |

## Freeze rule

- H1–H5 pass: candidate `factory-v0.8` detection task; POMDP maintenance is the
  second slice before the 0.8.0 package release.
- H2 or H3 fails: report negative/mixed; do not freeze; a new view or task is a
  new pre-registration.
- No post-hoc tuning of noise, horizon, window, fault-time range, or gates.

## Analysis

- Report positive rate, unique fault times, per-split samples.
- Report balanced accuracy, macro F1, ECE, Brier, and NLL for GBDT/MLP.
- Report training/inference cost if available.
- Negative/mixed results go first in the summary.

## Artifacts

- RFC 0033 / ADR 0044
- Raw results: `results/stochastic-fault/` (ignored)
