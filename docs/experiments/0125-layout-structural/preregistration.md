# Experiment 0125 — Layout-aware structural conditional policy

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** functional / structural conditional policy
- **Task:** `factory.layout.conditional.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/layout_structural.py`
- **CLI:** `python -m fabline layout-structural`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118–0124

## Question

Can a policy with **per-belt structural features** — depth, parent type, ancestor
counts, and belt position — materially beat the frequency policy on maximum-
throughput layout generation? Does removing the explicit spine flag change the
result? This tests whether the 0124 gap is an observability problem rather than
a model-capacity problem.

## Method

- Per-belt features (main policy, no explicit spine flag):
  - depth, child index, sibling count;
  - parent is series / parallel;
  - parallel ancestor count, series ancestor count;
  - belt index.
- Control policy: same features plus an explicit `spine = parallel_ancestors == 0`
  flag.
- Global features: target one-hot, budget, step, belt count, module fraction,
  splitter fraction.
- Belt scorer: MLP over `(belt features + global features)`, one score per belt.
- Kind head: MLP over global features, diamond vs belt.
- Training rows: actions from maximum-throughput layouts only; one model across
  all four configurations.
- Sampling: kind softmax restricted to budget-allowed actions; belt softmax over
  existing belts. Validity is guaranteed by construction.
- Baselines: random grammar, high-throughput frequency (0123), spine oracle
  (scripted ceiling).

## Seeds and blocks

- Train: 2,000 layouts per configuration, seeds 70,000–71,999.
- Pilot evaluation: 200 samples, seeds 90,000.
- Formal evaluation: 200 samples, fresh seeds 100,000.
- The pilot does not select the formal seeds and does not change the gates.

## Pilot (seeds 90,000)

| Configuration | Frequency | Structural | Spine flag | Oracle |
|---|---:|---:|---:|---:|
| ingot 14 | 0.545 | 0.880 | 0.830 | 1.000 |
| gear 16 | 0.530 | 0.735 | 0.735 | 1.000 |
| ingot 20 | 0.585 | 0.825 | 0.880 | 1.000 |
| gear 22 | 0.405 | 0.690 | 0.660 | 1.000 |
| **mean** | **0.516** | **0.783** | **0.776** | **1.000** |

The structural policy produces more unique successful layouts than frequency
on three configurations (13/12, 89/70, 84/60); gear 16 is 14/17, still above
the 0.80 gate. The explicit spine flag does not materially change the mean, so
the ancestor features carry the signal. The earlier feature-design exploration
used a redundant duplicate index and a zeroed spine slot; the table above is
the final module pilot, not that scratch run.

## Metrics note

Diversity is gated on the **number of unique successful layouts**, not only the
unique ratio among hits. A high-success policy has a larger denominator, so the
ratio can fall while the absolute number of distinct successes rises. Both are
reported.

## Gates

| Gate | Threshold |
|---|---|
| H1 structural validity | ≥0.99 on every configuration |
| H2 material success gain | structural mean ≥ frequency mean + 0.15 |
| H3 no material regression | structural success ≥ frequency − 0.05 on every configuration |
| H4 diversity count | structural unique successes ≥0.80 × frequency unique successes |
| H5 novelty | structural novelty ≥0.80 × frequency novelty |
| H6 spine-flag control | absolute mean difference ≤0.10 |
| H7 oracle ceiling | spine oracle success ≥0.99 |
| H8 reported | configs, budget, and ceiling reported |

## Freeze rule

- All gates pass: report a positive layout-aware structural baseline. Do not
  freeze a benchmark; the features are hand-engineered and the flow model is a
  proxy.
- H2 or H3 fails: report a negative/mixed boundary. Do not tune the features,
  width, epochs, or seeds.
- H4 fails: report a success/diversity trade-off; do not claim a better
  generator.
- H6 fails: the explicit spine flag is doing the work; do not claim structure
  learning.
- H1 or H7 fails: invalid audit/model; fix it before any claim.

## Analysis

- Report success, validity, unique count, unique ratio, and novelty for random,
  frequency, structural, spine-flag control, and oracle.
- Compare structural vs frequency and structural vs 0124's action-only policy.
- Report the gap to the oracle.
- Positive/negative results go first.
- This is a method audit, not a benchmark freeze.

## Do not

- Tune the flow capacities, training filter, or feature set to make the policy
  win.
- Call the per-belt features a graph neural network; this is a structural
  feature baseline.
- Freeze a benchmark on a task-layer proxy.
- Retune 0124's action-only model.
