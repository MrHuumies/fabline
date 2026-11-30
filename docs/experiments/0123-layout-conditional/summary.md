# Experiment 0123 — Maximum-throughput conditional layout generation

- **Status:** complete (positive functional baseline; no benchmark freeze)
- **Date:** 2026-11-30
- **Type:** functional / conditional generation
- **Task:** `factory.layout.conditional.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/tasks/layout_flow.py`,
  `src/fabline/harness/layout_conditional.py`
- **CLI:** `python -m fabline layout-conditional`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118–0122,
  [generative coverage review](../../coverage-review-generative.md)

## Result in one paragraph

**The functional target is real but a count baseline is not a generator.** On
fresh evaluation seeds, random grammar reaches maximum throughput on
**0.160–0.440** of layouts, while the high-throughput frequency policy reaches
**0.455–0.630** — a gain of **0.145–0.295** — and all six gates pass. The
scripted spine oracle reaches **1.000** everywhere, so frequency remains
**0.370–0.545** below the ceiling. On the small budgets its successes also
collapse: unique ratio **0.090 (ingot 14)** and **0.121 (gear 16)**, with
novelty **0.000** and **0.091**. This is a positive functional baseline with
clear headroom, not a frozen benchmark.

## Method

- Flow model: series-parallel, fixed module capacities. Miner 2.0 ore/tick,
  belt 1.0, splitter/merger 2.0, furnace 2.0 ore→ingot, assembler consumes
  2 ingot per gear and outputs at most 1.0 gear/tick, depot 2.0.
- Maximum throughput: **2.0 ingot/tick**, **1.0 gear/tick**.
- Grammar: the 0118 splitter/merger layouts, budgets 14/16/20/22.
- Policies:
  - **random grammar** — one generator sample;
  - **high frequency** — per-step action counts from training layouts whose
    flow throughput equals the maximum;
  - **spine oracle** — replace the first unparallelized main-line belt with a
    diamond until another diamond cannot fit. Scripted ceiling, not learned.
- Train: 2,000 layouts per configuration, seed start 70,000.
- Eval: 200 samples per policy/configuration, seed start 80,000.

## Formal results

| Configuration | Policy | Valid | Max success | Unique ratio | Novelty |
|---|---|---:|---:|---:|---:|
| ingot 14 | random | 1.000 | 0.305 | 0.230 | 0.000 |
| ingot 14 | **frequency** | **1.000** | **0.500** | **0.090** | **0.000** |
| ingot 14 | spine oracle | 1.000 | 1.000 | 0.005 | 1.000 |
| gear 16 | random | 1.000 | 0.160 | 0.313 | 0.400 |
| gear 16 | **frequency** | **1.000** | **0.455** | **0.121** | **0.091** |
| gear 16 | spine oracle | 1.000 | 1.000 | 0.005 | 0.000 |
| ingot 20 | random | 1.000 | 0.440 | 0.682 | 0.350 |
| ingot 20 | **frequency** | **1.000** | **0.630** | **0.421** | **0.415** |
| ingot 20 | spine oracle | 1.000 | 1.000 | 0.005 | 1.000 |
| gear 22 | random | 1.000 | 0.315 | 0.873 | 0.455 |
| gear 22 | **frequency** | **1.000** | **0.490** | **0.633** | **0.565** |
| gear 22 | spine oracle | 1.000 | 1.000 | 0.005 | 1.000 |

The oracle emits one deterministic layout per configuration, so its unique
ratio is not a diversity claim. It is a ceiling reference.

## Gates

| Gate | Result |
|---|---|
| H1 random not solved | **pass**, 0.160–0.440 ≤ 0.50 |
| H2 oracle ceiling | **pass**, 1.000 |
| H3 frequency gain | **pass**, +0.145 to +0.295 |
| H4 frequency success | **pass**, 0.455–0.630 ≥ 0.45 |
| H5 validity | **pass**, 1.000 |
| H6 reported | pass |

## Interpretation

- **The objective is non-trivial.** Random grammar is not solved at any
  configuration, and the scripted oracle has a clean 1.000 ceiling.
- **Frequency is a strong count baseline, not a diverse generator.** It gains
  on random but collapses on the small budgets: 9–11 unique successes with
  novelty near zero. The larger budgets retain more diversity.
- **The gap to the ceiling is the method target.** Frequency is 0.37–0.55
  below the oracle. A conditional neural policy that samples actions and learns
  which belts are on the spine is the next slice.
- **The flow model is a proxy.** Capacities are fixed and chosen for a clear
  bottleneck structure; this is not `FactoryWorld` physics and not a
  throughput simulator.
- **No freeze.** The oracle is scripted and the only learned/count baseline is
  frequency; a benchmark needs a learned method near a meaningful ceiling with
  stable gates.

## Next

1. Do not freeze a benchmark on 0123.
2. Add a neural conditional policy over the same actions and compare success,
   diversity, and novelty with frequency and the spine oracle.
3. If the neural policy closes part of the gap, decide then whether a
   benchmark freeze is justified.
4. World-level splitter/merger entities remain a separate opt-in RFC/ADR.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/layout-conditional/` (ignored)
