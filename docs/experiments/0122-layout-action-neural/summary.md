# Experiment 0122 — Neural rewrite-action layout policy

- **Status:** complete (positive baseline; no benchmark freeze)
- **Date:** 2026-11-30
- **Type:** generative / neural action policy
- **Task:** `factory.layout.grammar.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/layout_action_neural.py`
- **CLI:** `python -m fabline layout-action-neural`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118–0121

## Result in one paragraph

**A small neural rewrite-action policy matches the grammar distribution without
collapsing.** On fresh seeds, the MLP policy is **100% valid**, with unique
ratios **0.525 (ingot 14)** and **0.705 (gear 16)** versus random **0.45 /
0.515**, and novelty **0.295 / 0.355** versus random **0.067 / 0.252**. It is
close to the frequency policy (unique 0.535 / 0.615) and clearly above the
biased control (1 layout). All seven gates pass. This is a positive neural
baseline, not a frozen benchmark.

## Method

- Actions: `(kind, belt_index)` at each step; apply via `_replace_belt`.
- Features: target one-hot, budget, step, belt count, previous kind/index.
- Model: MLP 64×64; kind head 2, index head 32; Adam 1e-3, 60 epochs.
- Train: 2,000 layouts per configuration; 16,828 rows; 6,946 parameters.
- Samples: 200 per policy/configuration.
- Formal seed start: 40,000.
- Baselines: random, frequency, biased.

## Formal results

| Configuration | Policy | Valid | Unique ratio | Novelty |
|---|---|---:|---:|---:|
| ingot 14 | random | 1.000 | 0.450 | 0.067 |
| ingot 14 | frequency | 1.000 | 0.535 | 0.243 |
| ingot 14 | **neural** | **1.000** | **0.525** | **0.295** |
| ingot 14 | biased | 1.000 | 0.005 | 0.000 |
| gear 16 | random | 1.000 | 0.515 | 0.252 |
| gear 16 | frequency | 1.000 | 0.615 | 0.341 |
| gear 16 | **neural** | **1.000** | **0.705** | **0.355** |
| gear 16 | biased | 1.000 | 0.005 | 0.000 |

## Gates

| Gate | Result |
|---|---|
| H1 random validity | **pass**, 1.000 |
| H2 neural validity | **pass**, 1.000 |
| H3 neural diversity | **pass**, ≥0.80 × random |
| H4 neural novelty | **pass**, ≥0.80 × random |
| H5 frequency match | **pass**, ≥0.80 × frequency |
| H6 biased collapse | **pass**, 1 layout |
| H7 reported | pass |

## Interpretation

- **Action-level generation solves validity.** The neural policy is 100% valid
  by construction; the token GRU was 29–44% valid.
- **The MLP matches the diversity distribution.** It beats random unique ratio
  and novelty, and is close to the frequency policy; no mode collapse.
- **The task is a distribution-matching control.** Random, frequency, and neural
  all pass; this is not a discriminating benchmark. No freeze.
- **The neural baseline is not the end.** A graph/series-parallel model or a
  conditional/functional target is the next method slice.
- **The pilot held.** Pilot neural unique 0.95/1.00, novelty 0.737/0.750; formal
  0.525/0.705, 0.295/0.355.

## Next

1. Do not freeze a benchmark on 0122; all three policies pass.
2. A graph/series-parallel generative model or a conditional target
  (throughput/constraint) is the next generative slice.
3. Keep the grammar and action policy as ceilings.
4. Splitter/merger world entities and throughput simulation remain separate
  follow-ups.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/layout_action_neural.py`
- Raw results: `results/layout-action-neural/` (ignored)
