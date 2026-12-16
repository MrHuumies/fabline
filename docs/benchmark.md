# Benchmark protocol

This document defines how methods are compared on FABLINE. The benchmark is a
contract: frozen tasks, frozen splits, fixed budgets, standard reports.

**Current factory benchmark:** [`factory-v0.19`](../benchmarks/factory-v0.19/card.md)
(hidden-node identity, standard under the 0135 count-aware decoder).
**Current drone benchmark:** [`drone-v0.1`](../benchmarks/drone-v0.1/card.md)
(world #2; frozen 2026-12-16; separate and never mixed with factory scores).
Run the factory benchmark with:

```bash
.venv/bin/python -m fabline benchmark-v19 --out results/factory-v0.19
.venv/bin/python -m fabline benchmark-v19 --out results/factory-v0.19 \
  --check-expected benchmarks/factory-v0.19/expected/summary.json
```

| Benchmark | Status | Headline |
|---|---|---|
| `factory-v0.19` | standard | hidden-node identity; combined MLP hybrid ARI 0.872 / count 0.613 |
| `factory-v0.18` | standard | latent cluster; combined MLP ARI 0.852 |
| `factory-v0.17` | standard | latent edge; combined GBDT AUROC 0.975 / AP 0.911 |
| `factory-v0.16` | standard | latent confounder; GBDT AUROC 0.800 / AP 0.681 |
| `factory-v0.15` | standard | active intervention; active-low AUROC 0.834 / AP 0.776 |
| `factory-v0.14` | standard | edge recovery; logistic AUROC 0.914 / AP 0.835 |
| `factory-v0.13` | standard | root-cause diagnosis; graph MLP top-1 0.6625 |
| `factory-v0.12` | standard | dynamic order arrivals; Q 271.1/0.70 |
| `factory-v0.11` | challenge | junction route control; Q 641.6/0.20 |
| `factory-v0.10` | standard | generic merge family; relative MAE 0.051 |
| `factory-v0.9` | standard | queue-aware merge composition; relative MAE 0.095 |
| `factory-v0.8` | standard/challenge | fault detection; POMDP maintenance |
| `factory-v0.7` | standard/challenge | path shift; merge topology |

`factory-v0.1`–`factory-v0.6` remain frozen for provenance. The authoritative
result for each release is its `expected/summary.json`; the card explains scope
and caveats. Do not copy benchmark numbers into new protocol docs.

## Drone benchmark (frozen)

[`drone-v0.1`](../benchmarks/drone-v0.1/card.md) is the first **frozen**
isolated world #2 benchmark (2026-12-16; tag `drone-v0.1`; never mixed with the
factory ladder). It packages four tasks (gap-waypoint, random-search,
noisy-partial-report, canonical collision-swap) with fresh episode-seed splits
and compact feedforward reference baselines. Initial draft runs on retired test
seeds exposed a method-specific learned-baseline gate failure (H6); ADR 0102
replaced learned-baseline gates with task-validity/scripted/trivial reference
gates and pinned fresh test seeds `312000–312009`. Learned baselines remain
reported reference results; the frozen test block passes all nine
task-validity gates, all four replay checks, and the expected-summary check
(0 mismatches). Frozen by ADR 0103 after explicit owner approval; changes
require a new benchmark version.

```bash
.venv/bin/python -m fabline benchmark-drone-v01 --out results/drone-v0.1
.venv/bin/python -m fabline benchmark-drone-v01 --out results/drone-v0.1 \
  --check-expected benchmarks/drone-v0.1/expected/summary.json
```

## Goals

- Compare methods fairly on the same world and tasks.
- Separate task performance from sample, compute, memory, and update cost.
- Make negative results and scope conditions visible.
- Keep results reproducible months later.

## Task suite

A benchmark release is a set of tasks with pinned versions:

```text
benchmark: factory-v0.19
reference: factory-v0.18
tasks:
  - hidden-node
splits: topology-grouped train / val / test; fixed seeds per task
seeds: fixed per task; see benchmark.toml
budgets: per task
```

Each task has a card. A task is not part of a benchmark until it has:

- a precise label or reward definition;
- a deterministic generator or episode source;
- disjoint splits;
- at least one trivial baseline and one strong baseline;
- a metric and a compute budget;
- known pitfalls.

## Splits

- **Random by episode** — never random by frame.
- **Grouped** — by layout seed, generator family, or scenario, so near-duplicates
  do not cross splits.
- **Compositional** — train on mechanic combinations AB and BC; test on AC and
  ABC.
- **Distribution shift** — unseen layouts, recipes, ore densities, noise levels,
  delays, or entity mixes.
- **Temporal** — later episodes or later world versions as test.
- **Private holdout** — a small set not used during development, if the benchmark
  is public.

Splits are generated from a manifest and validated for disjointness.

## Baselines

Every task declares its applicable baselines:

| Baseline | Use |
|---|---|
| Random / uniform | Floor for control and classification |
| Scripted expert | Strong reference and demonstration source |
| Mean / persistence | Floor for regression and next-state |
| Linear / logistic | Cheap learned baseline |
| GBDT | Strong tabular baseline |
| MLP | Standard neural baseline |
| GNN / transformer | Structured and sequence baselines |
| PPO / SAC | Control baselines |
| Behavior cloning | Imitation baseline |
| Classical search / planner | Planning baseline |

A method is not comparable unless it is run at a declared compute and data
budget. If a baseline is not applicable, say why in the task card.

## Metrics

Task metrics:

- regression: MAE, RMSE, R²;
- classification: accuracy, balanced accuracy, AP, AUROC, calibration;
- control: return, success rate, throughput, optimality gap;
- next-state: MSE, cosine, downstream probe;
- planning: success rate, plan length, optimality gap;
- causal: intervention error, counterfactual accuracy.

Cross-cutting metrics:

- **sample efficiency** — steps or episodes to a threshold;
- **compute efficiency** — wall-clock, FLOPs where available, GPU-hours;
- **update cost** — time and memory to adapt to a new task/view;
- **inference cost** — latency at batch 1 and 256, throughput;
- **retention** — old-task performance after adaptation;
- **transfer** — forward/backward transfer;
- **robustness** — performance under shift, noise, delay, dropout;
- **calibration** — reliability of predicted uncertainty.

## Protocol

1. Pre-register the question, hypothesis, conditions, seeds, budgets, metrics,
   and kill criteria.
2. Run at least 5 seeds; 10 preferred. Report mean and 95% confidence interval.
3. Use paired comparisons where possible (same seeds, same data, same budget).
4. Fix the compute budget, not just the epoch count. Report both.
5. Do not tune on the test split. Use validation for selection.
6. Report negative results in the first paragraph.
7. Record the exact versions, git commit, hardware, and config hash.
8. Keep raw JSONL/Parquet; commit summaries and configs.

## Reports

Every benchmark run produces:

- `report.md` — human-readable tables and caveats;
- `results.jsonl` — one record per run;
- `config.json` — resolved config and versions;
- `env.json` — hardware, OS, Python, library versions;
- `manifest.json` — dataset and split hashes.

A report without a config hash and version pins is not a result.

## Benchmark lifecycle

- **Draft** — tasks may change; results are exploratory.
- **Frozen** — tasks, splits, seeds, and baselines are pinned; results are
  comparable.
- **Retired** — kept for provenance; no new results.

Frozen benchmarks are immutable tags. Changes require a new version. Do not
silently edit a task and compare new results to old ones.

## Leaderboard

A local leaderboard is enough at first. If a public leaderboard is added:

- require a reproducible config and a compute declaration;
- separate tracks by budget and modality;
- allow negative and null results;
- publish the evaluation script;
- keep a private holdout.

## Anti-patterns

- comparing methods at different compute or data budgets;
- reporting a single seed;
- tuning on test;
- changing the world between methods;
- conflating a data artifact with a method result;
- hiding missing views or label leakage;
- claiming a general result from one task;
- treating the leaderboard as the project goal.
