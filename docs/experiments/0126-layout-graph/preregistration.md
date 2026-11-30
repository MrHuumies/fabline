# Experiment 0126 — Graph/tree conditional layout policy

- **Status:** preregistered
- **Date:** 2026-11-30
- **Type:** functional / graph conditional policy
- **Task:** `factory.layout.conditional.v1` (task-layer; no frozen benchmark)
- **Code:** `src/fabline/harness/layout_graph.py`
- **CLI:** `python -m fabline layout-graph`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0041, ADR 0055, experiments 0118–0125

## Question

Can a message-passing graph encoder learn the structural rule — which belts are
on the main series spine — from the layout topology alone, without the 0125
hand-engineered ancestor counts? Does it match the structural feature baseline?

## Method

- Graph: one node per module and one per `Series`/`Parallel` composite; edges
  are parent-child, undirected, with self-loops.
- Node features: type one-hot (7 module types + series + parallel), depth,
  child index, child count. **No parent-type, ancestor-count, or spine flag.**
- Message passing: 3 layers of `h <- h + MLP([h, mean_neighbors(h)])`, with a
  global mean pooled vector.
- Belt scorer: MLP over `(belt node embedding + global scalar features)`.
- Kind head: MLP over `(global pooled embedding + global scalar features)`.
- Global scalars: target one-hot, budget, step, belt count, module fraction,
  splitter fraction.
- Training rows: actions from maximum-throughput layouts only; one model across
  all four configurations.
- Sampling: kind softmax over budget-allowed actions; belt softmax over existing
  belts. Validity is guaranteed by construction.
- Baselines: random grammar, high-throughput frequency (0123), 0125 structural
  feature policy, spine oracle (scripted ceiling).

## Seeds and blocks

- Train: 2,000 layouts per configuration, seeds 70,000–71,999.
- Pilot evaluation: 200 samples, seeds 90,000.
- Formal evaluation: 200 samples, fresh seeds 110,000.
- The pilot does not select the formal seeds and does not change the gates.

## Pilot (seeds 90,000)

| Configuration | Frequency | Structural | Graph | Oracle |
|---|---:|---:|---:|---:|
| ingot 14 | 0.545 | 0.880 | 0.820 | 1.000 |
| gear 16 | 0.530 | 0.735 | 0.720 | 1.000 |
| ingot 20 | 0.585 | 0.825 | 0.870 | 1.000 |
| gear 22 | 0.405 | 0.690 | 0.755 | 1.000 |
| **mean** | **0.516** | **0.783** | **0.791** | **1.000** |

The graph policy produces more unique successful layouts than frequency on
every configuration (19/12, 22/17, 113/70, 104/60). It matches the 0125
structural feature policy without ancestor counts.

## Metrics note

Diversity is gated on the **number of unique successful layouts**, not only the
unique ratio among hits. A high-success policy has a larger denominator, so the
ratio can fall while the absolute number of distinct successes rises. Both are
reported.

## Gates

| Gate | Threshold |
|---|---|
| H1 graph validity | ≥0.99 on every configuration |
| H2 material success gain | graph mean ≥ frequency mean + 0.15 |
| H3 no material regression | graph success ≥ frequency − 0.05 on every configuration |
| H4 diversity count | graph unique successes ≥0.80 × frequency unique successes |
| H5 novelty | graph novelty ≥0.80 × frequency novelty |
| H6 matches structural | graph mean ≥ structural mean − 0.05 |
| H7 oracle ceiling | spine oracle success ≥0.99 |
| H8 reported | configs, budget, and ceiling reported |

## Freeze rule

- All gates pass: report a positive graph/tree baseline. Do not freeze a
  benchmark; the flow model is a task-layer proxy.
- H2 or H3 fails: report a negative/mixed boundary. Do not tune the graph,
  features, layers, width, or seeds.
- H4 fails: report a success/diversity trade-off.
- H6 fails: the hand-engineered structural features are still necessary at this
  budget; report the gap and stop.
- H1 or H7 fails: invalid audit/model; fix it before any claim.

## Analysis

- Report success, validity, unique count, unique ratio, and novelty for random,
  frequency, structural, graph, and oracle.
- Compare graph vs frequency, graph vs 0125 structural, and graph vs oracle.
- Report the gap to the oracle.
- Positive/negative results go first.
- This is a method audit, not a benchmark freeze.

## Do not

- Add ancestor-count, parent-type, or spine-flag features to the graph model.
- Tune the flow capacities, training filter, or seeds to make the graph win.
- Call the task-layer flow proxy `FactoryWorld` throughput.
- Freeze a benchmark on a task-layer proxy.
