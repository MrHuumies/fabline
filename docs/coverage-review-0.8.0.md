# Coverage review — FABLINE 0.8.0 (full surface)

> **Historical review.** This is a point-in-time record, not current status.
> The living coverage map is [`coverage-map.md`](coverage-map.md).


- **Status:** complete; full-surface review
- **Date:** 2026-11-28
- **Scope:** frozen `factory-v0.1`–`factory-v0.8`, P0–P3, experiments
  0001–0101, the spatial diagnostic, and the `v0.8.0` release
- **Related:** [coverage map](coverage-map.md), the frozen benchmark cards,
  [P2 review](coverage-review-p2.md), the private P3 review,
  [0.3.0 review](coverage-review-0.3.0.md),
  [0.4.0 review](coverage-review-0.4.0.md),
  [0.5.0 review](coverage-review-0.5.0.md), the
  [roadmap](roadmap-0.5.0-0.8.0.md), and the
  [`v0.8.0` release](https://github.com/MrHuumies/fabline/releases/tag/v0.8.0)

## Verdict

FABLINE now has a broad, mostly coherent benchmark surface: supervised
tabular/relational learning, control, planning, calibration, causal
intervention, production/assembly/orders, multi-agent coordination, faults, and
belief-state control. The strongest results are scripted/oracle references and
tabular/GBDT baselines; the weakest are learned long-horizon, multi-agent, and
belief-state policies.

0.8.0 closes the **fault tier** with one standard detection task and one POMDP
challenge. It does **not** close the **spatial tier**: `factory-v0.7` remains
unfrozen after the 0099 H2 failure. That is the largest remaining benchmark gap.

The POMDP result is a real boundary, not a tuning invitation: the model-based
belief filter ties clock maintenance and the learned Q is far below it. The
task is frozen as a challenge. Further POMDP work would be a method experiment,
not a new coverage slice.

**Recommendation:** for coverage, the next slice should be the spatial/OOD
redesign, not another POMDP threshold sweep. A small inspection-aware POMDP
pre-registration is optional if the goal is to close that challenge; it should
not be the release headline.

## Benchmark inventory

| Benchmark | Status | Tasks | Key result | Coverage read |
|---|---|---|---|---|
| `factory-v0.1` | frozen standard | 8 supervised/control | 46 episodes; linear throughput R² 0.778; `graph_mp` 0.348; control solved by script/BC/Q | provenance core; immutable |
| `factory-v0.2` | frozen standard | 10 headline + 3 diagnostics | true CEM 462 = oracle; top-4 GBDT 0.923 balanced / ECE 0.0118; causal target R² 0.987 | planning, calibration, causal |
| `factory-v0.3` | frozen standard | 12 | order control 289.8; order planning 292.4 | demand-driven production |
| `factory-v0.4` | frozen coverage | 8 (7 pass, wired-cascade diagnostic) | CVaR +17.62; partial-throughput R² 0.897; triage 456 vs 378 | broad coverage tier |
| `factory-v0.5` | frozen assembly | 4/4 | assembly control Q 460; planning CEM 428/430; BOM R² 0.503; intervention R² 0.944 | assembly edge |
| `factory-v0.6` | frozen challenge | 1 | H1 +21.6, H2 1.00; BC 9.2/0.20, Q 0.0 | sequential crews |
| `factory-v0.7` | not frozen at 0.8.0; frozen in 0.9.0 (0102) | 1 diagnostic at 0.8.0 | 0099 H2 fail; redesigned as path-shift standard + merge-topology challenge | spatial/OOD closed for path geometry |
| `factory-v0.8` | frozen fault tier | 2 | detection 0.823/0.012; POMDP 176.0/0.60 vs 176.8/0.95 | fault tier; POMDP challenge |

The frozen versions are not additive: `factory-v0.2` and `factory-v0.3` reuse
the v0.1 core, `factory-v0.4` reuses v0.3 by reference, and `factory-v0.5`
reuses v0.4. `factory-v0.6` and `factory-v0.8` are independent opt-in surfaces.

## Coverage by research axis

| Axis | Evidence | Status | Read |
|---|---|---|---|
| Supervised tabular/vector | throughput-vector, bottleneck, fault/power, BOM | strong | linear/GBDT/MLP are useful; many tasks near saturation |
| Spatial/grid | masked-grid, control-dynamics, layout-shift | partial | clear-grid CNN works; large/random OOD does not separate; obstacle shift is real |
| Relational/graph | `graph_mp`, end-to-end MPNN, wired-cascade | partial | relational features help; public wired-cascade remains a diagnostic |
| Temporal/sequence | masked-window, next-state, GRU/Transformer baselines | partial | short horizons only; pure delay saturated; long-horizon memory absent |
| Control / RL | expand-control, crews, orders, assembly, recipes, contracts, POMDP | partial | tabular/scripted strong; deep RL negative at 10k |
| Planning / world models | triage/order/assembly CEM; linear transition models | partial | true-simulator planning positive on small spaces; linear rollout closed; nonlinear absent |
| Belief / POMDP | stochastic detection, POMDP maintenance | partial | detection standard; belief control still a challenge |
| Calibration / uncertainty | stochastic power, fault onset, maintenance | strong with skill | report skill first; new calibration views are closed |
| Causal / counterfactual | bottleneck labels, assembly intervention, causal removal | partial | task-level interventions; no graph recovery |
| Multi-agent | two/three-crew assignment, triage, sequential crews, communication | partial | centralized/scripted positive; learned local policies retired; communication negative |
| Production / assembly / orders | recipe, byproduct, contract board, orders, assembly | strong | queue state and orders supply the decisions |
| Faults / maintenance | fault recovery, preventive wire/machine, detection, POMDP | strong | detection and recovery solid; POMDP control challenge |
| OOD / robustness | scenario splits, stochastic power, layout-shift | weak | spatial H2 fail; no frozen layout split or private holdout |
| Generative | feasibility audit (0087) | absent | current grammar has only 7 line sequences; a richer grammar is required |
| Efficiency | 0088 table | descriptive | machine-dependent; not a leaderboard |

## What is covered and positive

### Supervised and structured prediction

- Throughput-vector is learnable (linear R² 0.778 on v0.1; 0.767 on v0.2).
- Grid and flattened entity views fail on the held-out composition; relational
  `graph_mp` stays positive (R² 0.537 on v0.2).
- Bottleneck labels are learnable (GBDT 0.965 accuracy / 0.949 balanced on
  v0.2).
- BOM forecast (GBDT R² 0.503) and assembly intervention (R² 0.944) add
  production-graph and causal-effect coverage.

### Control, production, and planning

- Expand-control is a small, solved construction puzzle; scripted/BC/Q reach
  success 1.00, random 0.02–0.07.
- Order control and planning are positive: value 289.8, Q 280.2, CEM = oracle
  292.4. Order success is saturated; fulfilled value is the headline.
- Queue-aware recipe choice (+40), byproduct purge (+28), and contract board
  (+22) are positive. The queue state is the decision variable.
- Assembly control/planning/BOM/intervention all pass in `factory-v0.5`.
- Crew scheduling, triage, preventive wire, and maintenance-threshold selection
  pass in `factory-v0.4`.
- Two/three-crew assignment, twin-line layouts, distributed visibility, report
  budgets, and three-bridge triage produced real coordination gains. The
  strongest are the two-crew gain, the triage oracle gap, and the distributed
  local/global visibility gap.

### Risk, calibration, and causality

- Reliability-contract selection replicates: CVaR +17.62 [13.90, 21.68] on the
  frozen suite; the fresh-seed confirmation was +17.05 [13.25, 21.15].
- Calibration is meaningful when the view has skill: top-4 fault GBDT balanced
  0.923 / ECE 0.0118; stochastic fault detection MLP 0.823 / ECE 0.012.
- Causal removal shows a task-level intervention signal: target GBDT R² 0.987
  vs type-only −0.074.
- Assembly intervention adds another causal-effect task (R² 0.944).

### Faults and belief state

- Fault recovery, preventive wire maintenance, and preventive machine
  maintenance are positive scripted tasks.
- Stochastic fault detection is a standard `factory-v0.8` task: 4,800 samples,
  5.0% positive, 48 unique onsets; MLP 0.823 balanced / ECE 0.012; hidden sensor
  view.
- POMDP maintenance is valid: H1/H2/H4/H5/H6 pass; the oracle has +17.5 net
  headroom; belief risk is calibrated (ECE 0.0066). It is a challenge because
  the belief filter ties periodic maintenance (176.0/0.60 vs 176.8/0.95).

## Challenge-tier status

| Task | Validity | Learned result | Why challenge |
|---|---|---|---|
| `factory-v0.6` sequential crew | H1 +21.6, H2 1.00 | BC 9.2/0.20; Q 0.0/0.00 | H3 misses by 0.8; H4 far below 0.60 |
| `factory-v0.8` POMDP maintenance | H1/H2/H4/H5/H6 pass; oracle +17.5 | Q 131.0/0.15; belief filter 176.0/0.60 | H3 misses by 0.8; filter ties periodic |

The earlier challenge cards (twin-line assignment, decentralized triage,
replacement handoff, recall+twin-line, maintenance calibration) are **not**
integrated into a frozen expected summary. They remain research artifacts, not
part of the frozen challenge tier.

The pattern is consistent: scripted/oracle references make the task valid, but
the current learned policies do not close the gap. Do not lower H3/H4; a larger
budget or a new method is a new pre-registration.

## Negative, saturated, and closed lines

### Representation and planning

- Wired-cascade is a public reproduction diagnostic: `graph_mp` R² 0.124,
  +0.018 vs vector, below the +0.05 graph gate. The gate was not lowered.
- Next-state is saturated by copy/linear; fault prediction and stochastic power
  are easy for GBDT and remain diagnostics.
- Sequence models add only +0.078 R² over flat MLP (below gate); the grid CNN is
  less fog-robust than flattened MLP; the end-to-end MPNN trails `graph_mp` by
  0.09.
- Pure-delay partial observability saturated; the masked feature-window task
  passes but is a diagnostic, not a new headline.
- The linear transition-model family is closed: one-step 162/0.20, ensemble
  184/0.40, two-step 188/0.40, true CEM 442/1.00. A nonlinear model is a new
  pre-registration.
- Deep/offline RL is negative at 10k steps: BC 249.8/0.80 (+6.6 vs random),
  PPO 169.0/0.44 (−74.3). A larger budget is a new pre-registration.
- Generative layout/recipe is infeasible on current content: 7 unique line
  sequences, diversity 0.080.

### Multi-agent and communication

- Partial per-crew visibility is binary on the 16×8 and twin-line layouts;
  radius sweeps are closed.
- Decentralized local-policy line is retired: local success 0.40, private Q
  0.47, compact Q/ensemble 0.40, tabular CTDE 0.00.
- Communication is negative on the current layout: local no-report 28.4/0.92
  vs report 17.2/0.72; the report action is retired.
- Replacement handoff and pair-aware policies are negative/mixed; asymmetric
  repair cost and random topology triage did not replicate; spread triage does
  not widen the triage gap.
- Margin-aware Q fragments the table; Q ensembles fix variance but not success.
  Do not add another Q/visibility/report sweep without a new contract.

### Production, orders, and calibration

- Production mix alone is a precondition, not a task: +3.2 over best fixed.
- Order-control success is saturated at 1.00; value is the headline.
- Single revealed contract is negative; the contract board is the positive
  version.
- Retention gating is private and negative: stage-1 +0.013, always-full at the
  oracle.
- Maintenance calibration is mixed: diagnostics GBDT ECE 0.0054, full view
  0.0929 (H2 fail). New calibration views are closed.
- POMDP maintenance H3 fails by 0.8; do not tune 0101.

## Remaining gaps

1. **Spatial/OOD is the largest benchmark gap.** `factory-v0.7` is unfrozen.
   The 0099 large/random shifts are too easy (CNN 0.952/0.984 vs base 0.967);
   the obstacle shift is a real weakness (0.798). The obstacle result is a
   diagnostic, not a frozen claim. A harder shift, a compositional split, or a
   topology change is needed.
2. **Learned belief-state control is a method gap.** The POMDP task is frozen
   and valid, but the filter ties periodic maintenance and the learned Q is
   weak. The open question is an action rule (inspection-aware/risk-based) or a
   harder wear regime, not another threshold sweep.
3. **Nonlinear world models/planning.** True-simulator planning works on small
   spaces; the linear transition family is closed. An MLP/GRU/Transformer
   transition model with rollout diagnostics is the next clean method gap.
   **Status:** 0106 tested an MLP transition and sequence-value head; the MLP
   CEM improved to 296/0.40 but stayed far below true 452/1.00, so the line is
   closed at this budget.
4. **Dynamic demand/order arrivals.** Orders are known at reset; there are no
   arrivals, cancellations, or demand shocks. The order line is positive but
   static. **Status:** 0107 implemented noisy next-order arrivals and froze
   `factory-v0.12` as a standard task (Q 271.1/0.70; oracle 316.2/0.90).
5. **Root-cause and causal graph recovery.** The fault tier has detection and
   control; RFC 0032's root-cause task was not implemented at review time.
   Causal work is task-level intervention, not graph recovery. **Status:**
   0108 implemented root-cause diagnosis on a known propagation graph and froze
   `factory-v0.13` as a standard task (graph MLP 0.6625 top-1 vs flat 0.294).
   **Status:** 0109 then implemented edge recovery from sampled interventions
   and froze `factory-v0.14` as a standard task (logistic AUROC 0.914 / AP
   0.835 vs correlation 0.874 / 0.784); adaptive interventions and latent
   variables remain open.
6. **Learned multi-agent/communication.** Centralized assignment and scripted
   triage are positive; learned local policies and the report action are
   negative. A new layout/communication contract or a learned MARL budget is
   high cost and should not be a first move.
7. **Deep/offline RL at scale.** The 10k-step negative is a budget/scope
   boundary, not a verdict on the methods. A larger budget is a new
   pre-registration.
8. **Generative grammar.** Infeasible on seven line sequences; a richer spatial
   grammar is a precondition, not a model-tuning problem.
9. **Methodological gaps.** Episode-cluster bootstrap is not uniform across
   tasks; there is no OR/CP-SAT baseline; several legacy challenge cards lack
   expected summaries; `factory-v0.4` has no layout split/private holdout; the
   efficiency table is descriptive, not a benchmark.

## Recommendation

For a **coverage** decision, the next slice should be the spatial/OOD redesign.
The POMDP follow-up is a method experiment, not a new benchmark.

| Option | Coverage gain | Cost | Risk | Priority |
|---|---|---|---|---|
| Spatial/OOD redesign (`factory-v0.7`) | closes the unfrozen 0.8.0 tier; tests layout/topology generalization | medium | prior H2 failure; needs a harder shift, not a seed sweep | **1** |
| Inspection-aware POMDP policy | converts a frozen challenge to standard; no new coverage | low–medium | overfitting one task; frozen benchmark | 2 (optional) |
| Nonlinear world model | planning/world-model coverage | medium–high | tested negative 0106; line closed at budget | 3 |
| Dynamic demand/order arrivals | demand uncertainty | medium | implemented 0107; standard `factory-v0.12` | 4 |
| Root-cause task | third fault-tier task | medium | implemented 0108; standard `factory-v0.13` | 5 |
| Edge recovery | causal graph learning | medium | implemented 0109; standard `factory-v0.14` | 6 |
| Learned multi-agent/communication | coordination/communication | high | near ceiling; negative history | 6 |
| Deep RL at larger budget | method gap | high | negative at 10k | 7 |
| Generative layout/recipe | grammar | high | infeasible on current content | 8 |

### If the goal is coverage: spatial first

A new spatial pre-registration should:

- keep layout and belief state independent;
- use a harder shift than the 0099 large/random conditions, or a compositional
  split where CNN and relational/MLP fail differently;
- target the obstacle/topology weakness rather than a seed sweep;
- require H1/H2 before any freeze;
- report the CNN, MLP, and relational baselines with CIs.

Do not reuse the 0097–0099 conditions after the H2 failure. A new pre-
registration, not a tune, is required.

### If the goal is to close the POMDP challenge

Run one small pre-registration on fresh seeds with an inspection-aware or
risk-threshold belief policy. Keep the 0101 task frozen; report the result as a
method experiment. Do not change the benchmark gates or the expected summary.

### Next-largest method gap

The nonlinear transition model is the cleanest planning follow-up after the
spatial decision. Use a small triage/assembly planning task, report one-step and
rollout error, and compare CEM with the true simulator; do not revive the linear
ridge family.

## What not to do next

- Do not tune the 0101 POMDP noise, hazard, threshold, or success gate.
- Do not add another calibration view; the calibration line is closed.
- Do not add another Q, visibility, report-budget, or margin-state sweep.
- Do not tune 0083/0085/0086 linear transition models.
- Do not train a generative model on the seven current line sequences.
- Do not tune PPO/BC after the 0092 block.
- Do not lower H3/H4 to convert a challenge into a standard task.
- Do not mix layout and belief state in one task.
- Do not edit frozen `factory-v0.1`–`factory-v0.8` assets.

## Release state

- `v0.8.0` is published; `factory-v0.8` is frozen with detection standard and
  POMDP maintenance challenge.
- `factory-v0.6` remains the sequential-crew challenge; v0.1–v0.5 are immutable.
- `factory-v0.7` was not frozen at 0.8.0; it is frozen in 0.9.0 (0102) with path-shift standard and merge-topology challenge.
- Public/private CI, the full expected-summary checks, ruff, mypy, and pytest
  are green.
- The POMDP expected-summary check reports zero mismatches.

## Map maintenance

Update the [coverage map](coverage-map.md) and the roadmap when the next
mechanic passes or fails. Do not add a new benchmark version until a
pre-registration has a gate result. This review is the decision record for the
post-0.8.0 scope choice.

## Postscript (2026-11-29)

Experiment 0102 implemented the recommended spatial/OOD redesign. `factory-v0.7`
is frozen with a standard **path-shift** task (CNN gap 0.140; entity MPNN
retention 0.988) and a challenge **merge-topology** task (best learned mean
shift R² −86.5; queue reference max relative MAE 0.131). The spatial coverage
gap is closed for path geometry; the merge bottleneck remains a method
challenge. The POMDP follow-up is still an optional method experiment, not a
new coverage slice.
