# Experiment 0125 — Layout-aware structural conditional policy

- **Status:** complete (positive baseline; no benchmark freeze)
- **Date:** 2026-11-30
- **Type:** functional / structural conditional policy
- **Task:** `factory.layout.conditional.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/layout_structural.py`
- **CLI:** `python -m fabline layout-structural`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118–0124

## Result in one paragraph

**Structural observability closes most of the 0124 gap.** A per-belt policy with
depth, parent type, ancestor counts, and belt position reaches mean
maximum-throughput success **0.785**, versus **0.546** for the frequency policy on the
same fresh 100,000 block — a **+0.239** gain. The 0124 action-only MLP was
**0.535** on its earlier 90,000 block; the controlled comparison is the
within-0125 frequency baseline. It produces more unique successful layouts than
frequency on every configuration, and all eight pre-registered gates pass. The
explicit spine-flag control is slightly lower (**0.759**), so the ancestor
features carry the signal rather than a hand-coded answer. The policy is still
**0.215 below the spine oracle** and the features are hand-engineered, so this
is a positive structural baseline, **not a frozen benchmark**.

## Method

- Per-belt features (main policy, no explicit spine flag):
  - depth, child index, sibling count;
  - parent is series / parallel;
  - parallel ancestor count, series ancestor count;
  - belt index.
- Spine-flag control: same features plus `parallel_ancestors == 0`.
- Global features: target one-hot, budget, step, belt count, module fraction,
  splitter fraction.
- Belt scorer: MLP over `(belt features + global features)`, one score per belt.
- Kind head: MLP over global features, diamond vs belt.
- Training rows: actions from maximum-throughput layouts only.
  - ingot 14: 586 high layouts; gear 16: 355; ingot 20: 845; gear 22: 609.
  - 12,301 action rows; 10,051 parameters (main), 10,115 (control).
- Train seeds: 70,000–71,999.
- Formal evaluation: 200 samples, fresh seeds 100,000.
- Pilot evaluation: seeds 90,000, disclosed in the pre-registration.
- Baselines: random grammar, high-throughput frequency (0123), spine oracle.

## Formal results

| Configuration | Policy | Valid | Max success | Unique | Unique ratio | Novelty |
|---|---|---:|---:|---:|---:|---:|
| ingot 14 | random | 1.000 | 0.290 | 11 | 0.190 | 0.000 |
| ingot 14 | frequency | 1.000 | 0.570 | 10 | 0.088 | 0.000 |
| ingot 14 | **structural** | **1.000** | **0.920** | **15** | **0.082** | **0.000** |
| ingot 14 | spine flag | 1.000 | 0.870 | 17 | 0.098 | 0.000 |
| ingot 14 | spine oracle | 1.000 | 1.000 | 1 | 0.005 | 1.000 |
| gear 16 | random | 1.000 | 0.205 | 15 | 0.366 | 0.267 |
| gear 16 | frequency | 1.000 | 0.480 | 12 | 0.125 | 0.083 |
| gear 16 | **structural** | **1.000** | **0.765** | **16** | **0.105** | **0.125** |
| gear 16 | spine flag | 1.000 | 0.695 | 15 | 0.108 | 0.067 |
| gear 16 | spine oracle | 1.000 | 1.000 | 1 | 0.005 | 0.000 |
| ingot 20 | random | 1.000 | 0.390 | 56 | 0.718 | 0.357 |
| ingot 20 | frequency | 1.000 | 0.560 | 63 | 0.563 | 0.397 |
| ingot 20 | **structural** | **1.000** | **0.850** | **108** | **0.635** | **0.380** |
| ingot 20 | spine flag | 1.000 | 0.845 | 93 | 0.550 | 0.323 |
| ingot 20 | spine oracle | 1.000 | 1.000 | 1 | 0.005 | 1.000 |
| gear 22 | random | 1.000 | 0.295 | 52 | 0.881 | 0.558 |
| gear 22 | frequency | 1.000 | 0.575 | 69 | 0.600 | 0.493 |
| gear 22 | **structural** | **1.000** | **0.605** | **84** | **0.694** | **0.607** |
| gear 22 | spine flag | 1.000 | 0.625 | 83 | 0.664 | 0.506 |
| gear 22 | spine oracle | 1.000 | 1.000 | 1 | 0.005 | 1.000 |

Mean success: random **0.295**, frequency **0.546**, structural **0.785**,
spine-flag control **0.759**, oracle **1.000**.

## Gates

| Gate | Result |
|---|---|
| H1 structural validity | **pass**, 1.000 |
| H2 material success gain | **pass**, +0.239 ≥ +0.15 |
| H3 no material regression | **pass** |
| H4 diversity count | **pass**, more unique successes on every configuration |
| H5 novelty | **pass** |
| H6 spine-flag control | **pass**, difference 0.026 ≤ 0.10 |
| H7 oracle ceiling | **pass**, 1.000 |
| H8 reported | pass |

## Interpretation

- **The gap was observability, not capacity.** Within the 0125 block, per-belt
  structural features move mean success from 0.546 to 0.785. The 0124
  action-only model was 0.535 on its own block; that is context, not a
  same-block contrast.
- **The explicit spine flag is not necessary.** Removing it changes the mean by
  0.026. The ancestor counts and parent type carry the signal.
- **Gear 22 remains the hard configuration.** Structural success is 0.605 vs
  0.575 frequency (+0.030), far below the other budgets. The 0.215 mean gap to
  the oracle is concentrated there.
- **Success and diversity moved together in absolute terms.** Structural
  unique successes are higher everywhere (15/10, 16/12, 108/63, 84/69), while
  the unique ratio is lower on the small budgets because there are many more
  successes. Both are reported.
- **The features are hand-engineered.** This is a structural feature baseline,
  not a graph neural network. The next method is a graph/tree encoder that
  learns the ancestor features from the layout structure.

## Next

1. Do not freeze a benchmark; the flow model is a task-layer proxy and the
   features are hand-engineered.
2. Add a graph/tree encoder over the layout expression and compare it with the
   structural feature baseline and the oracle.
3. Keep the structural policy as the observable-information ceiling for that
   model.
4. World-level splitter/merger entities remain a separate opt-in RFC/ADR.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/layout-structural/` (ignored)
