# Coverage map — model families, benchmarks, and mechanics

- **Status:** living design document
- **Date:** 2026-11-29
- **Purpose:** choose world mechanics and benchmarks because they expose a
  specific model weakness, not because they add content or serve one consumer.
- **Related:** [`testbed.md`](testbed.md), [`research-axes.md`](research-axes.md),
  [`coverage-review-0.1.2.md`](coverage-review-0.1.2.md),
  [`coverage-review-0.4.0.md`](coverage-review-0.4.0.md),
  [`coverage-review-0.8.0.md`](coverage-review-0.8.0.md),
  [`benchmarks/factory-v0.12/card.md`](../benchmarks/factory-v0.12/card.md)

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
5. Keep new mechanics opt-in so `factory-v0.1` stays frozen.
6. Report negative and saturated results first.
7. Do not add content volume without a diagnostic question.

This document is a map, not a commitment to implement every row.

**Current frozen benchmark:** `factory-v0.14` (edge recovery, standard). The
frozen ladder is `factory-v0.7` (path-shift standard, merge-topology challenge),
`factory-v0.8` (detection standard, POMDP challenge), `factory-v0.9`
(queue-aware merge composition), `factory-v0.10` (generic merge family),
`factory-v0.11` (junction route-control challenge), `factory-v0.12` (dynamic
order arrivals), `factory-v0.13` (root-cause diagnosis), and `factory-v0.14`
(edge recovery).

**Next step:** full document cleanup. After cleanup, adaptive intervention
selection or latent-variable causal discovery are candidate pre-registrations;
an end-to-end MPNN on the 0108 split is a method follow-up, not a new task.

## Current FABLINE surface

### Tasks

| Task | Kind | Observation | Status |
|---|---|---|---|
| throughput-vector | regression | vector | strong linear signal |
| throughput-grid | regression | grid | learned baselines fail to generalize |
| throughput-entities | regression | graph/entities | `graph_mp` helps; flattened baselines fail |
| next-state | self-supervised | vector | saturated by copy/linear |
| masked-grid | self-supervised | grid | useful spatial task |
| bottleneck | classification | graph/vector | counterfactual labels |
| expand-control | control | control view | small discrete construction puzzle |
| control-dynamics | self-supervised | control view | action-conditioned dynamics |
| fault prediction | classification | vector/diagnostics | easy for GBDT |
| fault onset | detection | sensors/entity views | small acoustic signal |
| fault recovery | control | diagnostics | two-action repair task |
| power brownout | classification | vector/power | easy for GBDT |
| power allocation | control | power/line | three-action priority task |
| fault + power | control | fault-power | four-action repair + priority task |
| partial throughput | regression | masked vector window | 60% dropout; history recovers ~70% |
| reliability contract | risk selection | aggregate power | mean/CVaR trade replicated |
| wired cascade | regression | wire/entity graph | graph cut is learnable |
| wire repair | control | ranked wire slots | budgeted prioritization |
| preventive wire | control | degraded wire | warning makes repair actionable |
| preventive machine | control | diagnostics | delayed-credit Q is unstable |
| maintenance threshold | bandit | context | representation fix; deterministic |
| view arrival | classification | multiview | contract only; consumer-side update methods |
| crew coordination | control/multi-agent | crew view | P2 debug; assignment, recall, triage |
| production scheduling | control/selection | recipe/board | P3; recipe, byproduct, contract board |
| assembly control | control | cell state | frozen in `factory-v0.5`; Q 460 |
| assembly planning | planning | initial cell | frozen; CEM 428 vs oracle 430 |
| assembly BOM | regression | cell state | frozen; GBDT R² 0.503 |
| assembly intervention | causal effect | cell state | frozen; GBDT R² 0.944 |
| triage planning | planning | crew-replan state | true CEM = oracle; learned value negative |
| fault calibration | calibration/detection | context + sensors | top-4 GBDT ECE 0.008 |
| causal removal | prediction | state + intervention | target GBDT R² 0.910 vs type-only −0.300 |
| root-cause diagnosis | causal/classification | graph + candidate nodes + leaf sensors | frozen standard in `factory-v0.13`; graph MLP 0.6625 top-1 vs flat 0.294 and prior 0.156 |
| edge recovery | causal/link prediction | intervention response matrix | frozen standard in `factory-v0.14`; logistic AUROC 0.914 / AP 0.835 vs correlation 0.874 / 0.784 |
| production mix | control | production | component 186 vs gear 150; no schedule gap |
| order control | control | production + orders | value 289.8; Q 280.2; random 226.4 |
| order planning | planning | order set | CEM = oracle 292.4; EDF 263.8 |
| order arrivals | control/demand arrival | production + revealed queue + noisy forecast | frozen standard in `factory-v0.12`; Q 271.1/0.70 vs fixed 226.2/0.60; oracle 316.2/0.90 |
| sequential crew repair | control/multi-agent | shared crew state | challenge in `factory-v0.6`; H1 +21.6, H2 1.00; BC 9.2/0.20 |
| crew communication | control/communication | local views + reports | negative; no-report 28.4/0.92 vs report 17.2/0.72 |
| layout-shift (0099) | regression | padded grid / layout summary | superseded; large/random shifts kept the straight graph; diagnostic |
| path-shift | regression | padded grid / entity graph | frozen standard in `factory-v0.7`; CNN gap 0.140; MPNN retention 0.988 |
| merge-topology | regression | padded grid / entity graph | frozen challenge in `factory-v0.7`; best learned R² −86.5; queue reference 0.131 |
| merge-composition | regression/compositional | topology + queue features | frozen standard in `factory-v0.9`; queue-linear relative MAE 0.095 vs CNN 0.367/MPNN 1.03; generic models diagnostic |
| merge-family | regression/compositional | entity graph + raw counts | frozen standard in `factory-v0.10`; count/sum MPNN R² 0.489, relative MAE 0.051, no queue formula |
| junction-route | control/routing | task buffer/price state | frozen challenge in `factory-v0.11`; capacity 732/0.80, Q 642/0.20 |
| nonlinear planning | planning/world model | triage state/action | 0106 mixed; MLP CEM 296/0.40 vs true 452/1.00; line closed at budget |
| stochastic fault detection | detection/calibration | noisy sensor window | frozen standard in `factory-v0.8`; MLP 0.823 balanced, ECE 0.012 |
| POMDP maintenance | control/belief state | noisy sensor history | frozen challenge in `factory-v0.8`; filter 176.0/0.60 vs periodic 176.8/0.95; H3 fails |

### Current baselines

- mean / persistence;
- linear / ridge;
- GBDT;
- MLP;
- `graph_mp` message-passing features;
- public CNN, MPNN, GRU, and Transformer baselines (`harness/models`; optional
  `train` extra);
- scripted, random, tabular Q, behavior cloning, CEM;
- scripted multi-agent assignment/triage, queue-aware recipe/contract policies,
  and deadline-aware order policies.

**Representative families now public:** CNN, end-to-end MPNN, Transformer, and
GRU/RNN baselines are in `harness/models`; calibration, CVaR/risk selection,
and bandits remain in their task harnesses. Deep RL was attempted on order
control (0092) and is negative at 10k steps; nonlinear world-model planning
(0106) is also negative at the current budget; dynamic order arrivals (0107)
add a standard tabular-Q task. Offline RL beyond behavior cloning, learned
multi-agent policies, causal graph recovery, and generative models remain
missing.

### 0.5.0 coverage release (frozen)

The first coverage release is merged on `main` and frozen as `factory-v0.4`;
wired-cascade remains a diagnostic:

| Task | Kind | Public result | Status |
|---|---|---|---|
| reliability-contract | risk selection | CVaR +17.62 [13.90, 21.68] | pass |
| partial-throughput | regression | window GBDT R² 0.897 | pass |
| wired-cascade | relational regression | graph_mp R² 0.124 (+0.018 vs vector) | diagnostic |
| crew-schedule | spatial scheduling | deadline Q 256.4/1.00 vs EDF 260 | pass |
| crew-triage | multi-agent control | oracle 456 vs greedy 378 | pass |
| preventive-wire | temporal control | preventive 260 vs reactive 195.3 | pass |
| recipe-choice | production control | buffer-aware 318 vs fast 278 | pass |
| maintenance-threshold | bandit/context | best fixed 0.7; learner 250 | pass |

Run with `python -m fabline coverage-suite --out results/factory-v0.4-coverage`.
The wired cascade is a **public reproduction gap** versus the private 0032
result; its +0.05 graph gate is unchanged, so it is not promoted. See
[`coverage-review-0.5.0.md`](coverage-review-0.5.0.md) for the release verdict
and the remaining package-release steps.

### Current benchmark families

| Family | Coverage | Read |
|---|---|---|
| Supervised tabular | strong | throughput, bottleneck, faults, power |
| Spatial | strong | masked-grid, path-shift, merge-topology, merge-composition/family; no scale transfer |
| Relational | partial | graph_mp, end-to-end MPNN, count/sum merge family; no graph recovery |
| Temporal / sequence | partial | next-state and control-dynamics; short horizons |
| Event detection | partial | fault onset; aggregate views |
| Control / RL | partial | small discrete tasks; deep RL negative at 10k (0092); dynamic demand Q standard (0107) |
| Offline / imitation | partial | scripted demos + BC; BC near random on orders; no offline RL |
| Planning / world models | partial | true-simulator triage/order planning positive; linear and nonlinear learned transition models negative (0083/0106) |
| Causal / counterfactual | strong | bottleneck labels, task-level removal (0079), root-cause diagnosis (0108), edge recovery (0109); adaptive/latent-variable discovery absent |
| Self-supervised | strong | next-state, masked-grid, control-dynamics |
| Robustness / OOD | partial | path shift, stochastic power, dynamic demand; no adversarial shift |
| Uncertainty / calibration | partial | power/fault calibration; maintenance calibration mixed; POMDP challenge |
| Efficiency | partial | cost experiments; not in the public benchmark |
| Multi-agent | partial | sequential two-crew challenge; local views/report negative; no learned solution |
| Generative | absent | no layout/recipe generation task |

## Model-family map

| Family | Inductive bias | Current diagnostics | Where it should fail | Candidate mechanic |
|---|---|---|---|---|
| Linear / ridge | additive, local linearity | next-state, throughput | nonlinear interactions, bottlenecks, faults | dynamic recipes, faults |
| MLP | dense feature interactions | throughput, fault/power classification | relational structure, variable entities, long horizons | graph/sequence tasks |
| GBDT | axis-aligned thresholds | throughput, bottleneck, faults, power | smooth dynamics, extrapolation, spatial structure | layout shift, continuous control |
| CNN | local spatial weight sharing | masked-grid | long-range dependencies, topology, variable layouts | larger maps, wired power |
| GNN / MPNN | permutation invariance, message passing | `graph_mp` features and an end-to-end MPNN (debug) | multi-hop constraints, global resources, planning | wired planning, multi-agent |
| Transformer | long-range attention, set/sequence flexibility | masked-window sequence task | locality, sample efficiency, long rollouts | sequence/relational tasks |
| RNN / GRU / LSTM / SSM | temporal memory | masked-window GRU | partial observability, delays, event timing | longer event sequences |
| World model | action-conditioned rollout | MLP transition/sequence planning (0106); negative rollout | compounding error, stochasticity, constraints | multi-step objective, uncertainty-aware planning |
| Model-free RL | sequential credit assignment | small tabular/scripted tasks; deep RL negative (0092) | sparse rewards, partial observability, multi-objective | dynamic demand, multi-agent |
| Offline RL / BC | offline policy learning | scripted demos + BC | distribution shift, extrapolation, recovery | offline shift tasks |
| Multi-agent RL | coordination/communication | centralized two-crew assignment and recall/replanning (debug) | shared resources, partial views, repeated failure | multi-agent workers |
| Causal models | interventions and counterfactuals | bottleneck labels, task-level removal (0079), root-cause graph diagnosis (0108), edge recovery (0109) | adaptive interventions, latent variables, unknown node sets | adaptive/latent-variable task |
| Generative models | distribution matching | none | validity, diversity, constraint satisfaction | layout/recipe generation |

## Model × benchmark matrix

`●` a diagnostic task exists (the family baseline may be missing), `◐` partial
or related coverage, `○` absent, `×` saturated.

| Model family | Tabular | Spatial | Relational | Temporal | Control | Planning | Causal | Robustness | Uncertainty | Multi-agent | Generative |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Linear | ● | ○ | ○ | ◐ | ◐ | ○ | ○ | ◐ | ○ | ○ | ○ |
| MLP | ● | ● | ◐ | ◐ | ● | ○ | ○ | ◐ | ◐ | ○ | ○ |
| GBDT | ● | ◐ | ○ | ◐ | ◐ | ○ | ○ | ◐ | ◐ | ○ | ○ |
| CNN | ○ | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| GNN / MPNN | ○ | ◐ | ◐ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Transformer | ○ | ○ | ◐ | ◐ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| RNN / SSM | ○ | ○ | ○ | ◐ | ◐ | ○ | ○ | ○ | ○ | ○ | ○ |
| World model | ○ | ○ | ○ | ○ | ○ | ◐ | ○ | ○ | ○ | ○ | ○ |
| Model-free RL | ○ | ○ | ○ | ○ | ◐ | ○ | ○ | ○ | ○ | ○ | ○ |
| Offline RL / BC | ○ | ○ | ○ | ○ | ◐ | ○ | ○ | ○ | ○ | ○ | ○ |
| Multi-agent RL | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Causal model | ○ | ○ | ◐ | ○ | ○ | ○ | ● | ○ | ○ | ○ | ○ |
| Generative | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |

The matrix says the largest gaps are **causal graph recovery, multi-agent,
partial observability, end-to-end relational/temporal models, calibration, and
public efficiency benchmarks**. Planning has a diagnostic now (0106), but it is
negative; more tabular throughput tasks would add little.

## Candidate mechanics

Scores are qualitative: **diagnostic value**, **reuse of existing code**, and
**cost**. Priority is P0 (do first), P1 (next), P2 (larger), P3 (optional).

| Mechanic | Weaknesses exposed | Benchmark types | Reuse | Cost | Priority |
|---|---|---|---|---|---|
| Partial observability: fog, delay, dropout | memory, belief state, rollout under uncertainty | POMDP control, state estimation, delayed prediction | high | low | **P0** |
| End-to-end relational/temporal baselines (no world change) | GNN, Transformer, RNN/SSM, world model | graph/sequence next-state, forecasting | high | low | **P0** |
| Calibration on stochastic power | calibration, risk sensitivity, robustness | calibration, risk-sensitive control | high | low | **P0** |
| Larger/random layouts | CNN receptive field, systematic generalization | layout shift, scale transfer | high | low | **P1** |
| Wired power topology and cascades | graph constraints, long-range dependence, failure propagation | cascade prediction, topology repair, constrained allocation | medium | medium | **P1** |
| Stochastic faults and sensor noise | calibration, robust control, anomaly detection | fault detection, risk-sensitive repair | high | low | **P1** |
| Multi-agent workers/vehicles | coordination, communication, credit assignment, partial views | cooperative control, communication limits, agent failure | low | high | **P2** |
| Routing / trains / long-distance logistics | long-horizon planning, nonlocal dependencies | routing, build-order, throughput under delay | low | medium | **P2** |
| Dynamic recipes / byproducts / queues | compositional generalization, constraint satisfaction | multi-input crafting, scheduling, transfer | medium | medium | **P3** |
| Root-cause diagnosis (implemented 0108) | causal attribution, graph use | root-cause classification on a known graph | medium | medium | **P1** |
| Edge recovery (implemented 0109) | graph recovery, confounding, sampled interventions | edge prediction from response matrices | medium | medium | **P1** |
| Adaptive intervention / latent-variable discovery | active causal discovery, confounding | intervention selection, latent-variable recovery | medium | high | **P2** |
| Deadlines / contracts / markets | credit assignment, multi-objective trade-offs | scheduling, auction/market control | low | medium | **P3** |
| Adversarial disruptions / sabotage | robustness, recovery, anomaly detection | attack/repair, anomaly detection | medium | medium | **P3** |
| Weather/environment effects | distribution shift, sensor/power robustness | shifted prediction and control | medium | medium | **P3** |
| Generative layout/recipe tasks | distribution matching, validity, diversity | layout/recipe generation | low | medium | **P3** |

## Prioritized roadmap

### P0 — no world changes

1. **Add representative baselines:** end-to-end GNN/MPNN, Transformer,
   CNN, and RNN/SSM on the existing graph, grid, and sequence tasks. This tests
   whether current tasks discriminate architectures before adding mechanics.
2. **Partial observability wrappers:** fog, delayed sensors, dropout, and
   observation masks on existing tasks. Wrappers are implemented. A masked
   feature-window task now shows the intended effect: a single masked frame
   loses R²; a 4-frame window recovers about 70% for linear/GBDT. See
   [experiment 0024](experiments/0024-masked-window/summary.md).
3. **Calibration and risk:** calibration metrics are implemented for stochastic
   power (Brier, NLL, ECE). Risk-sensitive control is implemented as a
   reliability-contract task and replicated on fresh seeds (+17.05 CVaR
   [13.25, 21.15] for a 4.59 mean premium). See
   [0022](experiments/0022-calibration-stochastic-power/summary.md) and
   [0031](experiments/0031-contract-confirm/summary.md).

### P1 — wired power and preventive maintenance (complete)

P1 added an opt-in wire-edge graph with branches and loops, bridge/loop faults,
cascade-size prediction (0032), budgeted repair (0033), timed repair (0034),
preventive wire maintenance (0035), preventive machine maintenance (0037), and
maintenance-threshold selection (0038). The risk-score noise (0036) and
contextual-threshold (0039) pilots were negative and are not promoted.

The remaining P1 question is **spatial scheduling with one crew and travel
time**. It ran as experiment 0040 (RFC 0010, ADR 0020): earliest-deadline-first 260 vs
impact-only 62.4, nearest 223.2, oracle 260. The travel gain clears the kill
rule. Deadline-aware Q (0041) then reaches 253.2 with 1.00 success, 97.4% of EDF
and +117 over the old Q. P1 now has a learned spatial-scheduling result.

The alternative remains:

- **Larger/random layouts:** add scale and layout-shift splits. This exposes
  CNN/MLP generalization weaknesses and reuses the generator.

### P2 — one new mechanic

The [P2 coverage review](coverage-review-p2.md) consolidates 0042–0059. The
line is saturated in several places. A replacement handoff formal (0060) is
mixed: replacement oracle +20 over no-replacement, but best scripted −38; not
promoted. A pair-aware deadline/value pilot (0061) is negative: greedy remains
best and no pair rule closes the gap. Full three-crew initial assignment (0062)
is positive: three greedy 476, oracle 520, two oracle 320; all gates pass.
Three-crew recall/recovery (0063) adds +156 over no-replan (516 vs 360) but is
shallow: oracle 520, gap +4. Asymmetric repair-cost triage (0066) is negative:
fresh seeds give greedy 386 and oracle 386, a zero gap; the pilot's +52 did not
replicate, so the cost axis is retired. Random-topology triage (0067) is also
negative: random gap +4 vs spread +18 on fresh seeds; the topology axis is
retired and P2 multi-agent is near its practical ceiling. P2 is closed.

**Started: multi-agent coordination.** A two-crew parallel repair assignment
(0042) passes: two crews score 260 vs single-crew 60; Q 260. A 40-seed
robustness run (0044) keeps the coordination gain: nearest 255.5, greedy 245,
pooled Q 225.5, oracle 260. The five-seed 0042 block was mildly optimistic, and
nearest is near-ceiling; Q is the non-saturated baseline. A partial per-crew
visibility pilot was negative: on the current layout visibility is binary
(radius ≤10 hides the bridges; ≥14 is effectively omniscient), so it is not
promoted (0043). Crew recall/replanning (0045) is positive but shallow: the
survivor's second dispatch is worth +154 over no-replan, but nearest is within
6 points of oracle and tabular Q fails H4. Twin-line randomized layouts (0046)
break the ceiling: oracle 441, greedy 419, nearest 361; the layout adds a real
assignment gap (+22 oracle over best scripted). Combining recall with the
twin-line layout (0047) preserves the recovery gain (+240) but not the layout
gap: oracle-greedy is +9 [0, 21], missing the +10 gate. Q fails on both. A compact relative-geometry Q (0048) lifts the twin-line
baseline from 233 to 422 vs oracle 442 (95.5%), but success is 0.50, below the
0.60 gate; the state is the active ingredient, not yet a reliable closure. A
margin-aware follow-up was a negative pilot (0049): slack bins fragment the
table and drop to 340-384. A compact-Q ensemble (0050) reaches 430 vs oracle
448, but success 0.50 still misses 0.60; one aliased seed remains. A
visibility/communication pilot (0051) is negative on twin-line (radius still
binary, reports add nothing), but the distributed 48×24 spread layout (0052)
makes radius-16 local visibility useful: global 778, local 680, delayed60 734;
local cost +98, communication gain +54, all gates pass. A simultaneous multi-orphan
pilot (0053) is negative. Sequential survivor dispatch (0054) is positive but
shallow: recovery +342, nearest 438, greedy/aware/oracle 460; order is the same
on every seed. Three-bridge triage with failure at 100 (0055) makes the initial
assignment matter: oracle 456, greedy 378, nearest 284; all gates pass. Private
views versus shared reports (0056) show a real communication gain: shared local
+40 and delayed60 +74 over private best; private nearest/aware collapse to 296.
A message budget or a stronger decentralized protocol is next.

The alternative remains:

- **Larger/random layouts:** scale and layout-shift splits.
- **Routing/trains/long-distance logistics:** long-horizon planning.

### P3 — optional

Dynamic recipes, deadlines/markets, adversarial disruptions, weather,
generative layout/recipe tasks.

**Assembler recipe choice (0070) is positive:** buffer-aware 318 vs fast 278
(+40) and one-step lookahead 278. The queue state is the decision variable; a
myopic lookahead is not enough. Under a tight power budget (0071), buffer-aware
stays at 314 vs fast 272; power-saver ties and headroom gating is worse, so
power is a robustness constraint, not a new decision. A blocking byproduct
queue (0072) is positive: purge-aware 302 vs fast 274 (+28); the purge action
is the new decision. A single revealed deadline contract was negative (0073):
deadline-aware tied buffer-aware/random; the task was easy or impossible. A
gear-contract board with an explicit contract choice (0074) is positive:
board-aware 112 vs best fixed 90 (+22), oracle 122. Triage planning (0076) is
positive for true-simulator CEM (454 vs oracle 454) but negative for a learned
value model (166); the task is in `factory-v0.2`, and the world-model gap remains
open. Decentralized private-view triage (0077) has a +288 local/global gap;
independent Q gains +122 over local greedy but succeeds only 0.47; it is
deferred. Fault calibration (0078) on the top-4 view is positive (GBDT ECE
0.008, balanced 0.950); base views are at majority. Counterfactual removal
(0079) is positive: target GBDT R² 0.910 vs type-only −0.300.
[`factory-v0.2`](../benchmarks/factory-v0.2/spec.md) is frozen at 10 headline
tasks on 159 core episodes plus planning, fault calibration, and causal
removal; fault prediction, stochastic power, and next-state are diagnostics,
and decentralized/generative are deferred. The
[0.3.0 coverage review](coverage-review-0.3.0.md) tested compact
relative-geometry Q plus an ensemble (0081, negative: 616/0.40) and tabular CTDE
(0082, negative: 248/0.00); the local-policy line is retired. Transition-model
planning (0083) is negative in rollout (one-step MSE 0.0182, CEM 162/0.20 vs
true 454/1.00). Maintenance calibration (0084) is mixed: diagnostics ECE
0.0054, full view 0.0929. The uncertainty ensemble (0085) improves CEM to
184/0.40 and the two-step model (0086) reaches 188/0.40, both far below true CEM
442/1.00. The generative feasibility audit (0087) is negative: only 7 unique
line sequences, diversity 0.080. The efficiency table (0088) is public; the
calibration, linear-transition, and generative lines are closed. Viewer QoL is
complete. The 0.4.0 demand-driven production line is reviewed below.

### 0.4.0 — demand-driven production (complete)

The [0.4.0 coverage review](coverage-review-0.4.0.md) consolidates 0089–0092.
The production-mix pilot (0089) is mixed: component 186 vs gear 150, but the
best schedule gains only 3.2 over best fixed, so the mix is a precondition, not
a standalone task. The order stream supplies the decision: order control (0090)
is positive (value 289.8/1.00, Q 280.2/1.00, random 226.4/0.88), and order
planning (0091) is positive (CEM = oracle 292.4/1.00, EDF 263.8/1.00). The
deep/offline RL baseline track (0092) is negative: BC 249.8/0.80 (+6.6 vs
random) and PPO 169.0/0.44 (−74.3). `factory-v0.3` is frozen at 12 tasks: the
v0.2 core plus order control and order planning. Production mix and BC/PPO are
diagnostics, not headline tasks. The next decision is a 0.5.0 scope decision;
the leading candidate is the Phase 1b assembly edge, not another order variant.

### 0.6.0 — assembly edge (frozen)

The assembly edge is implemented and frozen as `factory-v0.5`: assembly
control (Q 460 vs random 429.2), planning (CEM 428 vs oracle 430), BOM forecast
(GBDT R² 0.503), and recipe intervention (GBDT R² 0.944; +1.62 of +2.00 oracle
gain). It fills the production-graph, multi-input, causal-intervention, and
output-forecast gaps. Demand uncertainty, layout splits, and logged-data causal
identification remain deferred; see the `factory-v0.5` freeze review.

### 0.7.0 — sequential crew challenge

Phase 1 of the uncertain-repair line is frozen as `factory-v0.6` and released
in v0.7.0: two crews,
five targets, six actions, shared observation, 500 ticks. It is a **challenge**
task, not a solved control task. H1 coordination +21.6 and H2 scripted success
1.00 pass; H3 learned gap +9.2 misses by 0.8 and H4 learned success is 0.20
(BC 9.2, Q 0.0). The 0093 (3 targets) and 0094 (4 targets) conditions failed H1;
only 0095 (5 targets) is frozen. Local views and a budgeted report action were
tested in 0096 and are negative on this layout; the report action is retired.
The 0.8.0 scope is accepted as two independent benchmarks: the spatial
production grammar (`factory-v0.7`) and stochastic faults/POMDP
(`factory-v0.8`); see RFC 0033 / ADR 0044. The 0099 large/random candidate was
superseded: those shifts kept the same straight-line graph.

`factory-v0.7` is frozen in 0.9.0 (0102) with path-shift standard (CNN base
0.973, bent/wall 0.832, gap 0.140; entity MPNN retention 0.988) and
merge-topology challenge (best learned mean shift R² −86.5; queue reference max
relative MAE 0.131). The 0103 method experiment is positive: a queue-aware
linear calibration reaches held-out relative MAE 0.095 on a compositional merge
split, versus CNN 0.367 and MPNN 1.03. It is frozen as the standard
`factory-v0.9` task; `factory-v0.7` is unchanged. The 0104 generic merge-family
result is frozen as `factory-v0.10`: a count/sum MPNN with raw counts/ratios, no
queue formula, reaches held-out R² 0.489 and relative MAE 0.051; the mean MPNN
is the challenge diagnostic. The 0105 junction-route task is frozen as the
`factory-v0.11` challenge: capacity-aware 732/0.80, fixed gear 528/0.00,
tabular Q 642/0.20. The 0106 nonlinear planning follow-up is mixed/negative:
the MLP CEM improves to 296/0.40 over linear 186/0.20 but remains far below true
452/1.00; the nonlinear line is closed at this budget. The 0107 dynamic-arrival
task is positive and frozen as the standard `factory-v0.12`: tabular Q
271.1/0.70 vs the best fixed 226.2/0.60, forecast-aware 281.7/0.80, and the
schedule oracle 316.2/0.90. Q is not the strongest policy; the standard label is
based on the registered gates. `factory-v0.8` is frozen as the fault tier:
detection (0100) is standard (MLP 0.823 balanced, ECE 0.012), POMDP maintenance (0101) is a
challenge (filter 176.0/0.60 vs periodic 176.8/0.95; H3 fails by 0.8; oracle
+17.5). 0.9.0–0.13.0 are published. The [full coverage review](coverage-review-0.8.0.md)
recommended the spatial/OOD redesign; 0102 implemented it.

### 0.13.0 — dynamic demand (frozen)

The 0107 dynamic order-arrival task is frozen as the standard `factory-v0.12`:
five orders arrive over a 300-tick episode with jitter and a noisy next-order
forecast; the agent chooses the gear/component recipe and can pre-produce.
Tabular Q scores 271.1/0.70, the best fixed recipe 226.2/0.60, forecast-aware
281.7/0.80, and the schedule oracle 316.2/0.90. Q is not the strongest policy;
the standard label is based on the registered gates. The task adds a
demand-arrival axis beside the frozen order-control task, which reveals all
orders at reset.

### 0.14.0 — root-cause diagnosis (frozen)

The 0108 root-cause task is frozen as the standard `factory-v0.13`. A hidden
root fails on a seeded fault-propagation graph; four leaf sensors report noisy
severity. Train on topology families 0/1, validate on 2, and test on held-out
family 3. Graph MLP scores 0.6625 top-1 and 0.981 top-3, versus flat 0.294,
prior 0.156, and scripted downstream 0.319; ECE is 0.025. The graph and causal
direction are observed; this is root-cause diagnosis, not edge recovery.

### 0.15.0 — edge recovery (frozen)

The 0109 edge-recovery task is frozen as the standard `factory-v0.14`. A hidden
DAG is intervened on 16 times; the model recovers direct edges from the noisy
all-node response matrix. Logistic scores AUROC 0.914 / AP 0.835, versus the
correlation baseline 0.874 / 0.784 and prior 0.500 / 0.344; ECE is 0.035. Train
on families 0/1, validate on 2, and test on held-out family 3. This is
direct-edge recovery on a known node set, not full causal discovery.

### Next — document cleanup, then adaptive/latent-variable discovery

The immediate next step is a full documentation cleanup: stale states,
duplicated release notes, and unnecessary detail should be removed before new
work.

After cleanup, the causal candidates are adaptive intervention selection (choose
which node to intervene on next) and latent-variable discovery (unknown or
hidden nodes). Both are new pre-registrations; neither is part of 0109.

### P0 progress

- **Calibration metrics:** done for stochastic power (experiment 0022).
- **Partial-observability wrappers:** done. Pure-delay pilot saturated (0023);
  masked feature-window task passes its gates (0024).
- **Representative baselines:** complete for P0. Sequence baselines are a
  bounded negative (0025); grid CNN nearly solves the clear grid but is less
  fog-robust than flattened MLP (0026); end-to-end MPNN transfers on the
  compositional split but trails `graph_mp` by 0.09 (0027). Flattened views
  collapse on the held-out combination while relational views stay positive.
- **Risk-sensitive control:** complete for P0. The first two
  reliability-contract experiments (0028, 0029) had a sampling defect: block
  expansion overlapped adjacent blocks, so train/test were not disjoint. The
  fixed design (0030) aligned the distributions and measured +13.55 [10.50,
  16.95]. The fresh-seed confirmation (0031) passed all gates with +17.05
  [13.25, 21.15] for a 4.59 mean premium. The task is offline selection with a
  fixed operating policy; it is a P0 benchmark candidate, not part of frozen
  `factory-v0.1`.
- **P0 coverage is complete.** Calibration, partial observability,
  representative architecture baselines, and risk-sensitive control are all
  implemented and documented.
- **P1 wired power:** phase 1A and 1B complete. Cascade-size `graph_mp` R²
  0.431 vs vector 0.264 (0032). Budgeted wire repair: outage-ranked policy 260
  vs noop 79; tabular Q 212 with zero wasted repairs (0033). With 60-tick
  repairs, Q matches outage-ranked repair 223.2 and succeeds on every seed, but
  the repair-order gate fails (+2.4 vs +10); repair time matters, order is not
  robust (0034). Preventive maintenance makes a warning actionable: early repair
  260 vs reactive 185.6 vs noop 113.6; Q learns prevention on every seed (0035).
  Noisy warnings, multi-wire scheduling, and machine-wear prevention are
  follow-ups. A risk-score noise pilot found only a small prediction effect and
  is not promoted (0036). Preventive machine maintenance (0037) is a split
  result: threshold maintenance 250 vs noop 200, but Q collapses to
  always-maintain on three of five seeds and H2 fails. A threshold meta-action
  (0038) fixes the representation: UCB/epsilon select 0.7/0.8 and score 250,
  +72 over per-step Q. A contextual-threshold pilot found only +5 over the best
  fixed arm and is not promoted (0039). See the
  [0.1.2 coverage review](coverage-review-0.1.2.md) for the full read and the
  recommended next slice (per-entity crew scheduling with travel).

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

The [0.8.0 full-surface review](coverage-review-0.8.0.md) consolidates these
questions and makes the post-0.8.0 scope recommendation. The remaining decision
is the next coverage slice, not another tune of a closed line.

- Does per-entity crew scheduling with travel produce a travel-aware gain, or is
  impact-only already sufficient?
- Can multi-agent work on the current 16×8 layout? The centralized two-crew
  assignment works (0042/0044) and one crew recall is recoverable (0045), but
  partial per-crew visibility is binary on this layout (0043); repeated failure,
  a learned recovery policy, and larger layouts remain open.
- Which efficiency metrics belong in the public benchmark?
- Should maintenance/repair forecasts get calibration metrics, or is power
  calibration enough?
- Can adaptive intervention selection improve edge recovery over the sampled
  16-intervention budget? 0109 uses random interventions; this is a new task.
- Can a model recover a graph with hidden or latent variables, not just a known
  node set? 0109 assumes all variables are observed.
- Does an end-to-end MPNN improve on the 0108 graph-feature baseline, or is the
  hand-crafted distance/message feature set sufficient?

## Maintenance

Update this map when a task is added, retired, or found saturated. The map
should stay short enough to read in one sitting and specific enough to choose
the next mechanic without another strategy debate.
