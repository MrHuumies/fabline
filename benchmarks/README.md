# Benchmarks

Frozen benchmark releases live here as versioned configs and expected results.

```
benchmarks/
  factory-v0.1/
    benchmark.toml        # tasks, splits, seeds, budgets
    tasks/                # task configs
    baselines/            # baseline configs
    expected/             # reference results and tolerances
    card.md               # benchmark card
```

Rules:

- A frozen benchmark is immutable. Changes require a new version.
- Every benchmark pins world, observation, task, dataset, and baseline versions.
- Every task has a card.
- Every result records seeds, compute budget, config hash, and git commit.
- Retired benchmarks stay for provenance.

The first frozen benchmark is [`factory-v0.1`](factory-v0.1/card.md), tagged
`factory-v0.1`. It remains immutable; changes require a new benchmark version.

The 0.3.0 benchmark is [`factory-v0.2`](factory-v0.2/spec.md), frozen on
2026-11-24. It has 10 headline tasks on 159 core episodes plus planning,
fault-calibration, and causal-removal blocks. Its expected summary is in
`factory-v0.2/expected/summary.json`; the [freeze review](factory-v0.2/freeze-review.md)
records the scope cuts (no layout split; decentralized/generative deferred;
fault/power/next-state are diagnostics).

The 0.4.0 benchmark is [`factory-v0.3`](factory-v0.3/spec.md), frozen on
2026-11-26. It has 12 headline tasks: the v0.2 core plus order control and
order planning. The [freeze review](factory-v0.3/freeze-review.md) records the
scope cuts.

The 0.5.0 coverage release is [`factory-v0.4`](factory-v0.4/spec.md), frozen on
2026-11-27. It keeps v0.3 by reference and adds an eight-task coverage tier plus
public structured baselines. The expected summary is in
`factory-v0.4/expected/summary.json`; wired-cascade remains a diagnostic.

The 0.6.0 assembly release is [`factory-v0.5`](factory-v0.5/spec.md), frozen on
2026-11-27. It keeps v0.4 by reference and adds four tasks on the opt-in
production tree: assembly control, assembly planning, BOM forecast, and recipe
intervention. The expected summary is in `factory-v0.5/expected/summary.json`;
all four tasks pass. Demand uncertainty and layout splits are deferred.

The 0.7.0 sequential-crew release is [`factory-v0.6`](factory-v0.6/spec.md),
frozen on 2026-11-28. It adds one **challenge** task: two crews repair five
failed wires on a 32x32 wired-power layout with six actions per crew and a
shared observation. The task is valid (H1 +21.6, H2 1.00) but the learned
baselines fail (BC 9.2/0.20, Q 0.0/0.00), so it is a challenge, not a solved
control task. The expected summary is in `factory-v0.6/expected/summary.json`.

The 0.9.0 spatial release is [`factory-v0.7`](factory-v0.7/spec.md), frozen on
2026-11-29. It has two independent tasks: **path-shift** is standard (CNN mean
gap 0.140; entity MPNN retains 0.988), and **merge-topology** is a challenge
(best learned mean shift R² −86.5; queue reference max relative MAE 0.131). The
0099 large/random candidate was superseded because it kept the same straight-line
production graph.

The 0.10.0 merge-composition release is [`factory-v0.9`](factory-v0.9/spec.md),
frozen on 2026-11-29. It adds one **standard queue-aware** task: train on
straight + shared-assembler merges, test on the held-out shared furnace. A
queue-linear calibration reaches relative MAE 0.095, versus CNN 0.367 and MPNN
1.03; the generic models are challenge diagnostics. The expected summary is in
`factory-v0.9/expected/summary.json`.

The 0.11.0 merge-family release is [`factory-v0.10`](factory-v0.10/spec.md),
frozen on 2026-11-29. It adds one **standard generic relational** task: train on
straight + shared-assembler + 3:1 shared-furnace merges; test on the held-out
2:1 shared furnace. A count/sum MPNN reaches held-out R² 0.489 and relative MAE
0.051 without the queue formula; the mean MPNN is the challenge diagnostic. The
expected summary is in `factory-v0.10/expected/summary.json`.

The 0.12.0 route-control release is [`factory-v0.11`](factory-v0.11/spec.md),
frozen on 2026-11-29 as a **challenge**. A shared ore junction routes to a short
ingot branch or a higher-value gear branch. Capacity-aware routing scores
732.0/0.80 and the oracle 752.6/0.80, versus fixed gear 528.0/0.00; tabular Q
scores 641.6/0.20, so H3 fails and the task is a challenge. The expected summary
is in `factory-v0.11/expected/summary.json`.

The 0.13.0 demand-arrival release is [`factory-v0.12`](factory-v0.12/spec.md),
frozen on 2026-11-29 as a **standard** task. Orders arrive over time with a
noisy next-order forecast; the agent chooses the gear/component recipe.
Tabular Q scores 271.1/0.70, +44.9 over the best fixed recipe (226.2/0.60);
forecast-aware scores 281.7/0.80 and the schedule oracle 316.2/0.90. Q is not
the strongest policy; the standard label is based on the registered gates. The
expected summary is in `factory-v0.12/expected/summary.json`.

The 0.14.0 causal release is [`factory-v0.13`](factory-v0.13/spec.md), frozen on
2026-11-29 as a **standard** root-cause task. A hidden root fails on a seeded
fault-propagation graph; four leaf sensors report noisy severity. On the
held-out topology, graph MLP scores 0.6625 top-1 and 0.981 top-3, versus 0.294
for the best flat model, 0.156 for the prior, and 0.319 for the scripted
downstream heuristic; ECE is 0.025. This is root-cause diagnosis, not full edge
recovery. The expected summary is in `factory-v0.13/expected/summary.json`.

The 0.15.0 causal-edge release is [`factory-v0.14`](factory-v0.14/spec.md),
frozen on 2026-11-29 as a **standard** edge-recovery task. A hidden DAG is
intervened on 16 times; the model recovers direct edges from the noisy all-node
response matrix. Logistic scores AUROC 0.914 / AP 0.835 versus the correlation
baseline 0.874 / 0.784 and prior 0.500 / 0.344; ECE is 0.035. This is
direct-edge recovery on a known node set, not full causal discovery. The
expected summary is in `factory-v0.14/expected/summary.json`.

The 0.8.0 fault tier is [`factory-v0.8`](factory-v0.8/spec.md), frozen on
2026-11-28 with two independent tasks: stochastic fault detection (standard) and
POMDP preventive maintenance (challenge). Detection reaches MLP 0.823 balanced /
ECE 0.012 on a hidden sensor view. POMDP maintenance is valid but the belief
filter ties periodic maintenance (176.0/0.60 vs 176.8/0.95), so H3 fails by 0.8;
the learned Q is 131.0/0.15. The expected summary is in
`factory-v0.8/expected/summary.json`.
