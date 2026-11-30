# Experiment 0123 — Maximum-throughput conditional layout generation

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** functional / conditional generation
- **Task:** `factory.layout.conditional.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/tasks/layout_flow.py`,
  `src/fabline/harness/layout_conditional.py`
- **CLI:** `python -m fabline layout-conditional`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118–0122,
  [generative coverage review](../../coverage-review-generative.md)

## Question

Can a policy generate **maximum-throughput** layouts for a fixed item/budget,
and does an action-frequency policy beat random grammar? The flow model gives a
real objective beyond validity; the spine oracle gives a constructive ceiling.

## Method

- Flow model: series-parallel, fixed module capacities.
  Miner 2.0 ore/tick, belt 1.0, splitter/merger 2.0, furnace 2.0 ore→ingot,
  assembler 2.0 ingot per gear (output cap 1.0 gear/tick), depot 2.0.
- Maximum throughput: 2.0 ingot/tick, 1.0 gear/tick.
- Layouts: the 0118 grammar, budgets 14/16/20/22.
- Policies:
  - **random grammar**: one sample from the generator;
  - **high frequency**: per-step action counts from training layouts whose
    flow throughput equals the maximum;
  - **spine oracle**: replace the first unparallelized main-line belt with a
    diamond until the budget cannot fit another diamond. This is a scripted
    ceiling, not a learned method.
- Train: 2,000 layouts per configuration (seed start 70,000).
- Eval: 200 samples per policy/configuration (seed start 80,000).
- Metrics: validity, max-throughput success, unique ratio among successes,
  novelty against all training layouts.

## Pilot

500 training layouts, 50 samples, same seed bands:

| Configuration | Random success | Frequency success | Oracle success |
|---|---:|---:|---:|
| ingot 14 | 0.30 | 0.50 | 1.00 |
| gear 16 | 0.22 | 0.44 | 1.00 |
| ingot 20 | 0.46 | 0.62 | 1.00 |
| gear 22 | 0.34 | 0.58 | 1.00 |

The pilot showed the objective is non-trivial (random 0.22–0.46) and the
oracle reaches 1.00. Frequency is below the ceiling and its successes collapse
to few unique layouts. The formal block uses 4× the training layouts; the pilot
does not change the gates.

## Gates

| Gate | Threshold |
|---|---|
| H1 random not solved | random success ≤0.50 for every configuration |
| H2 oracle ceiling | oracle success ≥0.99 for every configuration |
| H3 frequency gain | frequency success ≥ random + 0.10 for every configuration |
| H4 frequency success | frequency success ≥0.45 for every configuration |
| H5 validity | random/frequency/oracle validity ≥0.99 |
| H6 reported | configuration, budget, and ceiling reported |

## Freeze rule

- All gates pass: report a positive **functional conditional baseline**. Do
  not freeze a benchmark; frequency is a count baseline, the oracle is
  scripted, and no learned method reaches the ceiling.
- H3 or H4 fails: report a negative/mixed functional boundary; do not tune the
  flow capacities, thresholds, or action policy.
- H1 fails: the objective is too easy; report it and stop.
- H2 fails: the oracle/flow model is wrong; fix it before any model claim.

## Analysis

- Report success, validity, unique ratio, and novelty per policy.
- Compare frequency with random and with the oracle ceiling.
- Report the gap between the best learned/count policy and the scripted
  ceiling; that gap is the next method target.
- Positive/negative results go first.
- This is a functional audit, not a new benchmark task.

## Do not

- Tune the flow capacities to make a policy win.
- Call the flow proxy `FactoryWorld` physics.
- Freeze a benchmark on a scripted oracle or a count baseline.
- Retune 0119/0121 token models or 0120/0122 action models.
