# Coverage map — model families, benchmarks, and mechanics

- **Status:** living design document
- **Date:** 2026-11-29
- **Purpose:** choose world mechanics and benchmarks because they expose a
  specific model weakness, not because they add content or serve one consumer.
- **Related:** [`testbed.md`](testbed.md), [`research-axes.md`](research-axes.md),
  [`coverage-review-0.8.0.md`](coverage-review-0.8.0.md),
  [`coverage-review-0.19.0.md`](coverage-review-0.19.0.md),
  [`coverage-review-generative.md`](coverage-review-generative.md),
  [`benchmarks/factory-v0.14/card.md`](../benchmarks/factory-v0.14/card.md)

Historical reviews are point-in-time records. This map is the current view.

## How to use this map

A task is **diagnostic** when it separates model families or exposes a boundary:
a family that should win does win, or a family that should fail fails for the
predicted reason. A task that every reasonable model solves is a control, not a
headline benchmark.

Rules for adding a mechanic or task:

1. Name the model weakness it should expose.
2. Name the benchmark family and the baseline families.
3. Fix the observation, action, label, split, metric, and version first.
4. Add a task card and, for research claims, a pre-registration.
5. Keep new mechanics opt-in so frozen benchmarks stay frozen.
6. Report negative and saturated results first.
7. Do not add content volume without a diagnostic question.

This document is a map, not a commitment to implement every row.

## Current frozen benchmark

**`factory-v0.19`** (hidden-node identity, standard) is current. The frozen
ladder is:

| Benchmark | Tier | Status |
|---|---|---|
| `factory-v0.7` | spatial | path-shift standard; merge-topology challenge |
| `factory-v0.8` | fault | detection standard; POMDP maintenance challenge |
| `factory-v0.9` | composition | queue-aware merge composition standard |
| `factory-v0.10` | composition | generic merge family standard |
| `factory-v0.11` | spatial control | junction route-control challenge |
| `factory-v0.12` | demand | dynamic order arrivals standard |
| `factory-v0.13` | causal | root-cause diagnosis standard |
| `factory-v0.14` | causal | edge recovery standard |
| `factory-v0.15` | causal | adaptive intervention selection standard |
| `factory-v0.16` | causal | latent-confounder robustness standard |
| `factory-v0.17` | causal | latent-edge recovery standard |
| `factory-v0.18` | causal | latent-cluster recovery standard |
| `factory-v0.19` | causal | hidden-node identity standard |

`factory-v0.1`–`factory-v0.6` remain frozen for provenance. See
[`benchmarks/README.md`](../benchmarks/README.md) for links and
[`docs/benchmark.md`](benchmark.md) for the protocol.

## Coverage by family

| Family | Coverage | Current read |
|---|---|---|
| Supervised tabular | strong | throughput, bottleneck, faults, power |
| Spatial | strong | masked-grid, path-shift, merge topology/composition/family; no scale transfer |
| Relational | partial | `graph_mp`, end-to-end MPNN, count/sum merge family; no graph recovery beyond 0109 |
| Temporal / sequence | partial | next-state and control-dynamics; short horizons |
| Event detection | partial | fault onset; aggregate and per-entity views |
| Control / RL | partial | small discrete tasks; deep RL negative at 10k; dynamic demand standard |
| Offline / imitation | partial | scripted demos + BC; no offline RL |
| Planning / world models | partial | true-simulator planning positive; linear and nonlinear learned transition models negative |
| Causal / counterfactual | strong | task-level removal, root-cause diagnosis, edge recovery, active intervention, confounder robustness, pair-level latent edges, latent clusters, hidden-node identity (frozen `factory-v0.19`), overlapping children (challenge 0136; factor negative 0137; oracle residualization mixed 0138); full latent graph absent |
| Self-supervised | strong | next-state, masked-grid, control-dynamics |
| Robustness / OOD | partial | path shift, stochastic power, dynamic demand; no adversarial shift |
| Uncertainty / calibration | partial | power/fault calibration; POMDP challenge |
| Efficiency | partial | cost experiments; not a public benchmark |
| Multi-agent | partial | sequential-crew challenge; local views/report negative; joint-action BC negative (0114); shallow ranker positive (0116); twin-line ranker mixed (0117) |
| Generative | partial | grammar feasible (0118); token n-gram/GRU negative (0119/0121); action policies positive but non-discriminating (0120/0122); functional audit below oracle (0123); action-only neural mixed (0124); structural positive (0125); graph/tree positive (0126); world junction audit splitter-positive/merger-mixed (0127); fixed-downstream ceiling positive (0128); macro ranker negative (0129); backpressure positive (0130); control env positive (0131); search negative (0132); order-aware positive but modest (0133); BC/search or close |

## Model-family map

| Family | Inductive bias | Current diagnostics | Where it should fail | Candidate mechanic |
|---|---|---|---|---|
| Linear / ridge | additive, local linearity | next-state, throughput | nonlinear interactions, bottlenecks, faults | dynamic recipes, faults |
| MLP | dense feature interactions | throughput, fault/power classification | relational structure, variable entities, long horizons | graph/sequence tasks |
| GBDT | axis-aligned thresholds | throughput, bottleneck, faults, power, pairwise edges | smooth dynamics, extrapolation, spatial structure | layout shift, continuous control |
| CNN | local spatial weight sharing | masked-grid, path-shift | long-range dependencies, topology, variable layouts | larger maps, wired power |
| GNN / MPNN | permutation invariance, message passing | `graph_mp`, end-to-end MPNN, merge family | multi-hop constraints, global resources, planning | graph recovery, planning |
| Transformer | long-range attention, set/sequence flexibility | masked-window sequence task | locality, sample efficiency, long rollouts | sequence/relational tasks |
| RNN / GRU / LSTM / SSM | temporal memory | masked-window GRU | partial observability, delays, event timing | longer event sequences |
| World model | action-conditioned rollout | MLP transition/sequence planning (0106), negative | compounding error, stochasticity, constraints | multi-step objective, uncertainty-aware planning |
| Model-free RL | sequential credit assignment | small tabular/scripted tasks; deep RL negative | sparse rewards, partial observability, multi-objective | dynamic demand, multi-agent |
| Offline RL / BC | offline policy learning | scripted demos + BC | distribution shift, extrapolation, recovery | offline shift tasks |
| Multi-agent RL | coordination/communication | centralized assignment and recall (debug) | shared resources, partial views, repeated failure | multi-agent workers |
| Causal models | interventions and counterfactuals | removal, root-cause diagnosis, edge recovery, active intervention, confounder robustness, pair-level latent edges, latent clusters, hidden-node identity (`factory-v0.19`), overlapping children (challenge 0136; factor negative 0137; residualization mixed 0138) | full latent graph, exact overlapping identity | learned residualizer / structural model |
| Generative models | distribution matching | grammar (0118), token n-gram/GRU negative (0119/0121), action-frequency (0120), neural action (0122), functional audit (0123), neural conditional mixed (0124), structural features (0125), graph/tree (0126) | world-level throughput/backpressure | opt-in world splitter/merger entities |

## Model × benchmark matrix

`●` a diagnostic task exists (the family baseline may be missing), `◐` partial
or related coverage, `○` absent, `×` saturated.

| Model family | Tabular | Spatial | Relational | Temporal | Control | Planning | Causal | Robustness | Uncertainty | Multi-agent | Generative |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Linear | ● | ○ | ○ | ◐ | ◐ | ○ | ○ | ◐ | ○ | ○ | ○ |
| MLP | ● | ● | ◐ | ◐ | ● | ○ | ○ | ◐ | ◐ | ○ | ○ |
| GBDT | ● | ◐ | ○ | ◐ | ◐ | ○ | ◐ | ◐ | ◐ | ○ | ○ |
| CNN | ○ | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| GNN / MPNN | ○ | ◐ | ◐ | ○ | ○ | ○ | ◐ | ○ | ○ | ○ | ○ |
| Transformer | ○ | ○ | ◐ | ◐ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| RNN / SSM | ○ | ○ | ○ | ◐ | ◐ | ○ | ○ | ○ | ○ | ○ | ○ |
| World model | ○ | ○ | ○ | ○ | ○ | ◐ | ○ | ○ | ○ | ○ | ○ |
| Model-free RL | ○ | ○ | ○ | ○ | ◐ | ○ | ○ | ○ | ○ | ○ | ○ |
| Offline RL / BC | ○ | ○ | ○ | ○ | ◐ | ○ | ○ | ○ | ○ | ○ | ○ |
| Multi-agent RL | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Causal model | ○ | ○ | ◐ | ○ | ○ | ○ | ● | ○ | ○ | ○ | ○ |
| Generative | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |

The largest gaps are **adaptive/latent-variable causal discovery, multi-agent,
partial observability, end-to-end relational/temporal models, calibration, and
public efficiency benchmarks**. More tabular throughput tasks would add little.

## Candidate mechanics

Scores are qualitative: **diagnostic value**, **reuse of existing code**, and
**cost**. Priority is P0 (do first), P1 (next), P2 (larger), P3 (optional).

| Mechanic | Weaknesses exposed | Benchmark types | Reuse | Cost | Priority |
|---|---|---|---|---|---|
| Adaptive intervention (implemented 0110) | active selection, budget allocation | intervention selection | medium | medium | **P1** |
| Latent-confounder robustness (implemented 0111) | hidden confounding | confounder-robust edge recovery | medium | medium | **P1** |
| Latent-edge recovery (implemented 0112) | latent pair structure | pair-level latent-edge recovery | medium | medium | **P1** |
| Latent-cluster recovery (implemented 0113) | latent group structure | cluster recovery | medium | medium | **P1** |
| Hidden-node identity recovery (frozen `factory-v0.19`) | hidden nodes, unknown count/sets | overlapping children / full latent graph | medium | high | **P1** |
| Multi-agent workers/vehicles | coordination, communication, credit assignment, partial views | cooperative control, communication limits, agent failure | low | high | **P1** |
| Deep/offline RL at a larger budget | sample efficiency, credit assignment | control under shift | medium | high | **P2** |
| Routing / trains / long-distance logistics | long-horizon planning, nonlocal dependencies | routing, build-order, throughput under delay | low | medium | **P2** |
| Adversarial disruptions / sabotage | robustness, recovery, anomaly detection | attack/repair, anomaly detection | medium | medium | **P3** |
| Weather/environment effects | distribution shift, sensor/power robustness | shifted prediction and control | medium | medium | **P3** |
| Junction control (fixed one-assembler downstream; 0133 order-aware positive but modest) | build planning, order, routing, throughput | BC/search or close the line | medium | high | **P1** |

## Closed lines

Do not retune these at their recorded budgets; a new mechanism, budget, or
pre-registration is required.

- Linear and nonlinear transition planning (0083/0085/0086/0106).
- Local-policy multi-agent control and tabular CTDE (0081/0082).
- Retention/view gating and the guarded adaptation cost line.
- Generative grammar (0087): too few unique sequences.
- Deep/offline RL at 10k steps (0092).
- Fixed-graph junction route control (0105): challenge; H3 not lowered.
- Joint-action BC on sequential crews (0114): 0.0/0.04 vs assigned 33.6/1.00; H2/H3 fail.
- PPO on order control (0115): 247.3/1.00 at 100k vs random 243.2, BC 257.2, Q 259.5; H1/H3 fail.
- POMDP maintenance (0101): challenge; H3 not lowered.
- Merge-topology (0102): challenge; H3 not lowered.

## Next

1. The strongest remaining causal candidate is **hidden-node identity
   recovery**: recover hidden nodes and a full latent graph, not only pair-level
   edges or clusters.
2. Learned multi-agent methods are mixed: rollout-ranked assignment matches the
   oracle on a shallow task and on twin-line score, but success is layout-limited
   and joint-action BC is negative; a harder-but-solvable task is a new
   pre-registration.
3. Deep/offline RL through 100k PPO is closed; a different objective is a new pre-registration.
4. The task-layer generative line is saturated; a functional throughput/constraint target or opt-in world splitter/merger entities is the next scope.

## What not to add yet

- more entity types without a diagnostic task;
- bigger maps without scale/shift benchmarks;
- photorealistic rendering;
- general vision or language benchmarks;
- a public leaderboard;
- mechanics that only make the game more fun;
- content that duplicates an existing saturated task.

## Decision rules

- **One weakness, one task.** If a mechanic does not name the model weakness it
  exposes, it is content, not a testbed addition.
- **Frozen benchmark stays frozen.** New mechanics are opt-in until a new
  benchmark version is deliberate.
- **Saturated tasks are controls.** Keep them, but do not headline them.
- **Prefer tasks where families fail differently.** A task where all models fail
  for the same reason is a boundary, not a discriminator.
- **Public surface stays legible.** New mechanics should be explainable in one
  card and runnable in one command.
- **Negative results count.** A failed mechanism is a boundary; report it first.

## Open questions

- Can a learned residualizer + count-aware bipartite model recover overlapping
  hidden identities beyond 0136's exact 0.000 / 0138's oracle 0.050, or is a
  full latent graph the next tractable target? 0112/0113/0134–0138 are partial
  latent tasks.
- Does a learned acquisition policy beat the active-low heuristic on 0110, or is
  upstream-first sufficient?
- Does an end-to-end MPNN improve on the 0108 graph-feature baseline, or is the
  hand-crafted distance/message feature set sufficient?
- Can a learned multi-agent policy beat scripted triage on a larger,
  randomized layout, or is the task at its practical ceiling?
- Can a BC/search policy close the 0133 3-gear order gap, or is the env still
  too shallow (random max 29 vs flow 31)? No task is frozen.
- Is a larger deep/offline RL budget worth a new pre-registration?

## Maintenance

Update this map when a task is added, retired, or found saturated. Keep it short
enough to read in one sitting and specific enough to choose the next mechanic
without another strategy debate.
