# Task card — stochastic fault detection

- **Task ID:** `factory.fault.stochastic-detect.v1`
- **Version:** 0.1.0
- **Status:** pilot positive; `factory-v0.8` candidate; not frozen
- **World:** `factory-0.1.0` 16×8 gear + opt-in faults (task-layer onset)
- **Owner:** FABLINE
- **Date:** 2026-11-28
- **RFC:** [`0033-0.8.0-spatial-grammar.md`](../rfcs/0033-0.8.0-spatial-grammar.md)
- **ADR:** [`0044-0.8.0-scope.md`](../decisions/0044-0.8.0-scope.md)
- **Experiment:** [`0100`](../experiments/0100-stochastic-fault/summary.md)

## Phenomenon

One machine has a stochastically scheduled fault. Its latent wear ramps over
the preceding 100 ticks; the agent sees only noisy temperature, vibration, and
acoustic summaries. The task is to predict whether a fault will start within the
next 20 ticks. The true wear and fault state are hidden from the observation.

## Contract

- **Observation:** 4-frame window of 10 features:
  - context: tick, score, machine count, blocked ticks;
  - sensors: mean/max temperature, vibration, acoustic (Gaussian noise 0.10);
  - **no wear or faulted channel**.
- **Label:** 1 if `tick < fault_tick <= tick + 20`.
- **Episode:** 16×8 gear line, 500 ticks; one target furnace; 5-tick samples.
- **Onset:** uniform in [200, 420]; one task-layer `fail_entity` injection;
  wear ramps from `fault_tick - 100`; deterministic wear is disabled.
- **Auto-repair:** 30 ticks; the label is about onset, not active faults.
- **Split:** by seed; seeds 60,000–60,059 (60 episodes; 4,800 samples).

## Baselines

| Baseline | Rule |
|---|---|
| majority | base rate |
| GBDT | 40-feature window |
| MLP | 40-feature window |

Calibration is reported on the test split (10 bins).

## Gates

| Gate | Threshold |
|---|---|
| H1 stochastic onset | >1 unique fault time; positive rate 0.5–50% |
| H2 detection skill | best GBDT/MLP balanced accuracy ≥0.60 |
| H3 calibration | best-skill model ECE ≤0.05 |
| H4 hidden view | no wear/faulted channel |
| H5 frozen hash | default world hash unchanged |

## Pilot result (0100)

4,800 samples; 5.0% positive; 48 unique fault ticks. GBDT balanced 0.745,
ECE 0.028; MLP balanced **0.823**, ECE **0.012**. H1–H5 pass.

## Caveats

- One target type (furnace), one fault per episode, one onset regime.
- Detection only; no inspect/repair/continue control.
- The wear ramp is a designed precursor; a random onset without a precursor is
  a different task.
- No root-cause prediction yet.
- No `factory-v0.8` freeze; the POMDP maintenance slice is next.

## Changelog

- 2026-11-28 — task card and pilot created; positive detection/calibration.
