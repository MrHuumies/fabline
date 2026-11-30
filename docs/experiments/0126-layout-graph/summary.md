# Experiment 0126 — Graph/tree conditional layout policy

- **Status:** complete (positive baseline; no benchmark freeze)
- **Date:** 2026-11-30
- **Type:** functional / graph conditional policy
- **Task:** `factory.layout.conditional.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/layout_graph.py`
- **CLI:** `python -m fabline layout-graph`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118–0125

## Result in one paragraph

**A message-passing graph encoder learns the structural rule without
hand-engineered ancestor features.** On the fresh 110,000 block, the graph
policy reaches mean maximum-throughput success **0.8075**, versus **0.555** for
frequency and **0.800** for the 0125 structural feature baseline — a **+0.2525**
gain over frequency. It matches the hand-engineered baseline overall and beats
it on gear 22 (**0.805 vs 0.730**), while the structural policy remains slightly
better on ingot 14 and gear 16. It produces more unique successful layouts than
frequency on every configuration, and all eight pre-registered gates pass. The
graph policy is still **0.1925 below the scripted oracle**, and the flow model
is a task-layer proxy, so this is a positive graph/tree baseline, **not a frozen
benchmark**.

## Method

- Graph: one node per module and one per `Series`/`Parallel` composite; edges
  are parent-child, undirected, with self-loops.
- Node features: type one-hot (7 module types + series + parallel), depth,
  child index, child count. **No parent-type, ancestor-count, or spine flag.**
- Message passing: 3 layers of `h <- h + MLP([h, mean_neighbors(h)])`, with a
  global mean pooled vector.
- Belt scorer: MLP over `(belt embedding + global scalars)`.
- Kind head: MLP over `(global pooled embedding + global scalars)`.
- Global scalars: target one-hot, budget, step, belt count, module fraction,
  splitter fraction.
- Training rows: actions from maximum-throughput layouts only.
  - ingot 14: 586 high layouts; gear 16: 355; ingot 20: 845; gear 22: 609.
  - 12,301 action rows; 47,491 parameters; 3 layers.
- Train seeds: 70,000–71,999.
- Formal evaluation: 200 samples, fresh seeds 110,000.
- Pilot evaluation: seeds 90,000, disclosed in the pre-registration.
- Baselines: random, high-throughput frequency (0123), 0125 structural feature
  policy, spine oracle.

## Formal results

| Configuration | Policy | Valid | Max success | Unique | Unique ratio | Novelty |
|---|---|---:|---:|---:|---:|---:|
| ingot 14 | random | 1.000 | 0.320 | 15 | 0.234 | 0.000 |
| ingot 14 | frequency | 1.000 | 0.595 | 9 | 0.076 | 0.000 |
| ingot 14 | structural | 1.000 | **0.870** | 17 | 0.098 | 0.000 |
| ingot 14 | **graph** | **1.000** | **0.820** | **14** | **0.085** | **0.000** |
| ingot 14 | spine oracle | 1.000 | 1.000 | 1 | 0.005 | 1.000 |
| gear 16 | random | 1.000 | 0.185 | 13 | 0.351 | 0.231 |
| gear 16 | frequency | 1.000 | 0.455 | 11 | 0.121 | 0.091 |
| gear 16 | structural | 1.000 | **0.730** | 8 | 0.055 | 0.375 |
| gear 16 | **graph** | **1.000** | **0.700** | **18** | **0.129** | **0.111** |
| gear 16 | spine oracle | 1.000 | 1.000 | 1 | 0.005 | 0.000 |
| ingot 20 | random | 1.000 | 0.430 | 64 | 0.744 | 0.453 |
| ingot 20 | frequency | 1.000 | 0.680 | 71 | 0.522 | 0.479 |
| ingot 20 | structural | 1.000 | 0.870 | 93 | 0.534 | 0.409 |
| ingot 20 | **graph** | **1.000** | **0.905** | **116** | **0.641** | **0.414** |
| ingot 20 | spine oracle | 1.000 | 1.000 | 1 | 0.005 | 1.000 |
| gear 22 | random | 1.000 | 0.330 | 52 | 0.788 | 0.558 |
| gear 22 | frequency | 1.000 | 0.490 | 59 | 0.602 | 0.525 |
| gear 22 | structural | 1.000 | 0.730 | 91 | 0.623 | 0.593 |
| gear 22 | **graph** | **1.000** | **0.805** | **105** | **0.652** | **0.619** |
| gear 22 | spine oracle | 1.000 | 1.000 | 1 | 0.005 | 1.000 |

Mean success: random **0.316**, frequency **0.555**, structural **0.800**,
graph **0.8075**, oracle **1.000**.

## Gates

| Gate | Result |
|---|---|
| H1 graph validity | **pass**, 1.000 |
| H2 material success gain | **pass**, +0.2525 ≥ +0.15 |
| H3 no material regression | **pass** |
| H4 diversity count | **pass**, more unique successes on every configuration |
| H5 novelty | **pass** |
| H6 matches structural | **pass**, 0.8075 ≥ 0.800 − 0.05 |
| H7 oracle ceiling | **pass**, 1.000 |
| H8 reported | pass |

## Interpretation

- **The graph encoder learns the structural rule.** It sees only node types and
  parent-child edges; it matches the 0125 policy that receives ancestor counts
  and parent type directly.
- **The graph wins where the structural features were weakest.** Gear 22 rises
  from 0.730 (structural) to 0.805 (graph), and ingot 20 from 0.870 to 0.905.
  The structural policy remains better on ingot 14 and gear 16.
- **Diversity is higher in absolute terms.** Graph unique successes are higher
  than frequency everywhere (14/9, 18/11, 116/71, 105/59), while the unique
  ratio is lower on some small budgets because there are more successes.
- **The oracle gap is 0.1925.** The oracle is a deterministic scripted rule,
  not a diverse generator; closing the rest is a separate objective.
- **No freeze.** The flow model is a task-layer proxy. A world-level
  splitter/merger mechanic or a benchmark freeze decision is a separate scope
  step.

## Next

1. Do not freeze a benchmark on this task-layer proxy.
2. Decide whether to add opt-in world-level splitter/merger entities
   (throughput/backpressure in `FactoryWorld`) with a new RFC/ADR.
3. Keep the graph policy as the learned ceiling for the task-layer functional
   target.
4. Do not retune 0124–0126 at this budget.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/layout-graph/` (ignored)
