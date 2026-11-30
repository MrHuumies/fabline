# Experiment 0124 — Neural conditional layout policy

- **Status:** complete (mixed/negative; no benchmark freeze)
- **Date:** 2026-11-30
- **Type:** functional / conditional policy
- **Task:** `factory.layout.conditional.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/layout_conditional_neural.py`
- **CLI:** `python -m fabline layout-conditional-neural`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118–0123

## Result in one paragraph

**The 0122 action MLP does not materially beat the frequency policy on the
functional target.** On the fresh 90,000 evaluation block, mean maximum-
throughput success is **0.535** for the neural policy versus **0.516** for
frequency — a gain of **+0.019**, below the pre-registered **+0.05** gate. The
policy improves gear 22 (**0.405 → 0.495**) and ingot 20 (**0.585 → 0.650**),
but regresses gear 16 (**0.530 → 0.395**) and collapses ingot-14 diversity
(unique ratio **0.075** vs **0.110**). H2 (material gain), H3 (no material
regression), and H4 (diversity) fail; validity, novelty, the oracle ceiling,
and reporting pass. The action features do not carry enough layout structure to
beat a count policy robustly. **No benchmark freeze.**

## Method

- Features and architecture: identical to 0122 (8 features, MLP 64×64, kind
  head 2, index head 32, Adam 1e-3, 60 epochs).
- Training rows: actions from maximum-throughput layouts only.
  - ingot 14: 586 high layouts; gear 16: 355; ingot 20: 845; gear 22: 609.
  - 12,301 action rows; 6,946 parameters.
- One conditional model across all four configurations.
- Sampling: budget-allowed kind, existing belt index; validity by construction.
- Baselines: random grammar, high-throughput frequency (0123), spine oracle.
- Train seeds: 70,000–71,999.
- Formal evaluation: 200 samples, fresh seeds 90,000.
- Pilot evaluation: seeds 80,000, disclosed in the pre-registration.

## Formal results

| Configuration | Policy | Valid | Max success | Unique ratio | Novelty |
|---|---|---:|---:|---:|---:|
| ingot 14 | random | 1.000 | 0.315 | 0.175 | 0.000 |
| ingot 14 | frequency | 1.000 | 0.545 | 0.110 | 0.000 |
| ingot 14 | **neural** | **1.000** | **0.600** | **0.075** | **0.000** |
| ingot 14 | spine oracle | 1.000 | 1.000 | 0.005 | 1.000 |
| gear 16 | random | 1.000 | 0.170 | 0.324 | 0.273 |
| gear 16 | frequency | 1.000 | 0.530 | 0.160 | 0.000 |
| gear 16 | **neural** | **1.000** | **0.395** | **0.139** | **0.182** |
| gear 16 | spine oracle | 1.000 | 1.000 | 0.005 | 0.000 |
| ingot 20 | random | 1.000 | 0.445 | 0.674 | 0.450 |
| ingot 20 | frequency | 1.000 | 0.585 | 0.598 | 0.343 |
| ingot 20 | **neural** | **1.000** | **0.650** | **0.654** | **0.482** |
| ingot 20 | spine oracle | 1.000 | 1.000 | 0.005 | 1.000 |
| gear 22 | random | 1.000 | 0.315 | 0.873 | 0.509 |
| gear 22 | frequency | 1.000 | 0.405 | 0.741 | 0.550 |
| gear 22 | **neural** | **1.000** | **0.495** | **0.697** | **0.565** |
| gear 22 | spine oracle | 1.000 | 1.000 | 0.005 | 1.000 |

Mean success: random **0.311**, frequency **0.516**, neural **0.535**, oracle
**1.000**.

## Gates

| Gate | Result |
|---|---|
| H1 neural validity | **pass**, 1.000 |
| H2 material success gain | **fail**, +0.019 < +0.05 |
| H3 no material regression | **fail**, gear 16 −0.135 |
| H4 diversity | **fail**, ingot 14 unique 0.075 vs 0.110 |
| H5 novelty | **pass** |
| H6 oracle ceiling | **pass**, 1.000 |
| H7 reported | pass |

## Interpretation

- **No material gain.** The neural policy is a near-tie on the mean and loses
  materially on gear 16. The 0122 action features are not enough for the
  functional target.
- **The wins are real but uneven.** Gear 22 gains +0.090 and ingot 20 gains
  +0.065, both with competitive novelty. Gear 16 regresses by 0.135.
- **Diversity is still a problem.** The neural policy produces fewer unique
  ingot-14 successes than frequency, so the success gain there is not a better
  generator.
- **The pilot held qualitatively.** Pilot mean was +0.005; formal mean is
  +0.019. Neither supports a material-gain claim.
- **The next method needs layout structure.** A graph or spine-aware model must
  observe which belts are on the main line; step/belt-count features cannot
  identify the bottleneck reliably.

## Next

1. Do not tune this model's features, width, epochs, or seeds.
2. Add a layout-aware graph/spine policy and compare it with the same frequency
   and oracle baselines.
3. Keep 0123's functional task and 0124's boundary; no benchmark freeze.
4. World-level splitter/merger entities remain a separate opt-in RFC/ADR.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/layout-conditional-neural/` (ignored)
