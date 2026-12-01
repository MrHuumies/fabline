# Changelog

All notable changes to FABLINE are recorded here. World and benchmark versions
are pinned separately; see [`benchmarks/factory-v0.19/card.md`](benchmarks/factory-v0.19/card.md).

## [0.20.0] — 2026-12-01

0.20.0 is the hidden-node release. It freezes `factory-v0.19` as a causal
**standard** task beside the immutable `factory-v0.7`–`factory-v0.18`.

- Add the hidden-node identity task (0134): recover an unknown number of hidden
  confounders, their observed child sets, and the hidden-to-observed edges.
  Train has two hidden nodes, validation three, test four.
- The 0134 threshold decoder is a challenge: ARI **0.756**, exact **0.263**,
  hidden count **0.313**.
- The 0135 count-aware decoder (spectral k estimate + threshold membership) is
  standard: combined MLP hybrid **0.872 ARI / 0.613 count / 0.871 edge F1 /
  0.550 exact**, versus threshold 0.776/0.287/0.740/0.263 and oracle-k
  0.874/0.625/0.874/0.562. All nine gates pass.
- Add the `benchmark-v19` runner, expected summary, and CI workflow.
- `factory-v0.18` and earlier benchmarks remain immutable.

## [0.19.0] — 2026-11-30

0.19.0 is the latent-cluster release. It freezes `factory-v0.18` as a causal
**standard** task beside the immutable `factory-v0.7`–`factory-v0.17`.

- Add the latent-cluster recovery task (0113): recover two latent groups of
  three observed nodes each from 16 interventions, using pair features plus
  response correlation.
- Correlation plus top-6 clustering reaches ARI **0.764** / exact **0.725**;
  combined MLP reaches **0.852 ARI / 0.8125 exact / 0.948 pair AP / 0.005
  ECE**. All eight gates pass.
- This is cluster-level latent-structure recovery, not hidden-node identity
  recovery.
- Add the `benchmark-v18` runner and a deterministic expected summary.
- `factory-v0.17`, `factory-v0.16`, `factory-v0.15`, `factory-v0.14`,
  `factory-v0.13`, `factory-v0.12`, `factory-v0.11`, `factory-v0.10`,
  `factory-v0.9`, `factory-v0.8`, and `factory-v0.7` remain immutable.

## [0.18.0] — 2026-11-29

0.18.0 is the latent-edge release. It freezes `factory-v0.17` as a causal
**standard** task beside the immutable `factory-v0.7`–`factory-v0.16`.

- Add the latent-edge recovery task (0112): recover which observed pairs share
  a hidden confounder, using intervention features plus response correlation.
- Correlation is imprecise (AUROC **0.918** / AP **0.680**); intervention-only
  GBDT is **0.875** / **0.431**; combined GBDT reaches **0.975** / **0.911** /
  **0.018 ECE**. All seven gates pass.
- This is pair-level latent-edge recovery, not full latent-graph recovery.
- Add the `benchmark-v17` runner and a deterministic expected summary.
- `factory-v0.16`, `factory-v0.15`, `factory-v0.14`, `factory-v0.13`,
  `factory-v0.12`, `factory-v0.11`, `factory-v0.10`, `factory-v0.9`,
  `factory-v0.8`, and `factory-v0.7` remain immutable.

## [0.17.0] — 2026-11-29

0.17.0 is the latent-confounder release. It freezes `factory-v0.16` as a
causal **standard** task beside the immutable `factory-v0.7`–`factory-v0.15`.

- Add the latent-confounder robustness task (0111): two hidden confounders
  influence observed nodes with a per-intervention state, creating strong
  spurious correlations without direct edges.
- Correlation is fooled (AUROC **0.510** / AP **0.324**); the selected GBDT
  reaches **0.800 AUROC / 0.681 AP / 0.091 ECE**. All six gates pass.
- This is confounder-robust edge recovery, not latent-structure recovery: the
  hidden confounders are not recovered as nodes or edges.
- Add the `benchmark-v16` runner and a deterministic expected summary.
- `factory-v0.15`, `factory-v0.14`, `factory-v0.13`, `factory-v0.12`,
  `factory-v0.11`, `factory-v0.10`, `factory-v0.9`, `factory-v0.8`, and
  `factory-v0.7` remain immutable.

## [0.16.0] — 2026-11-29

0.16.0 is the active-intervention release. It freezes `factory-v0.15` as a
causal **standard** task beside the immutable `factory-v0.7`–`factory-v0.14`.

- Add the adaptive intervention selection task (0110): a hidden DAG is
  intervened on 8 times; the policy chooses the next node from observed
  responses; a logistic edge model recovers direct edges.
- Active-low (upstream-first) scores **AUROC 0.834 / AP 0.776 / ECE 0.041**,
  versus random **0.772 / 0.701** and oracle-degree **0.859 / 0.804**. The
  active gain is +0.062 AUROC / +0.075 AP.
- All seven gates pass. The task is active selection on a known node set, not
  latent-variable discovery.
- Add the `benchmark-v15` runner and a deterministic expected summary.
- `factory-v0.14`, `factory-v0.13`, `factory-v0.12`, `factory-v0.11`,
  `factory-v0.10`, `factory-v0.9`, `factory-v0.8`, and `factory-v0.7` remain
  immutable.

## [0.15.0] — 2026-11-29

0.15.0 is the causal-edge-recovery release. It freezes `factory-v0.14` as a
causal **standard** task beside the immutable `factory-v0.7`–`factory-v0.13`.

- Add the edge-recovery task (0109): a hidden DAG is intervened on 16 times;
  the model recovers direct edges from the noisy all-node response matrix.
  Train on topology families 0/1, validate on 2, and test on the held-out
  random DAG 3.
- Logistic scores **AUROC 0.914 / AP 0.835**, versus the correlation baseline
  **0.874 / 0.784** and prior **0.500 / 0.344**; ECE is 0.035. All six gates
  pass.
- This is **direct-edge recovery on a known node set**, not full causal
  discovery: interventions are sampled, not adaptive, and there are no latent
  variables.
- Add the `benchmark-v14` runner and a deterministic expected summary.
- `factory-v0.13`, `factory-v0.12`, `factory-v0.11`, `factory-v0.10`,
  `factory-v0.9`, `factory-v0.8`, and `factory-v0.7` remain immutable.

## [0.14.0] — 2026-11-29

0.14.0 is the causal-root-cause release. It freezes `factory-v0.13` as a
causal **standard** task beside the immutable `factory-v0.7`–`factory-v0.12`.

- Add the root-cause diagnosis task (0108): a hidden root fails on a seeded
  fault-propagation graph; four leaf sensors report noisy severity; the model
  ranks six candidate roots. Train on topology families 0/1, validate on 2, and
  test on the held-out random DAG 3.
- Graph MLP scores **0.6625 top-1** and **0.981 top-3** on the held-out
  topology, versus flat 0.294, prior 0.156, and scripted downstream 0.319; ECE
  is 0.025. All six gates pass.
- The task is **root-cause diagnosis**, not full edge recovery: the graph and
  causal direction are observed. Edge recovery from interventions remains open.
- Add the `benchmark-v13` runner and a deterministic expected summary.
- `factory-v0.12`, `factory-v0.11`, `factory-v0.10`, `factory-v0.9`,
  `factory-v0.8`, and `factory-v0.7` remain immutable.

## [0.13.0] — 2026-11-29

0.13.0 is the dynamic-demand release. It freezes `factory-v0.12` as a
demand-arrival **standard** task beside the immutable `factory-v0.7`–`factory-v0.11`.

- Add the dynamic order-arrival task (0107): orders arrive over time with a
  noisy next-order forecast; the agent chooses the gear/component recipe and
  can pre-produce before demand is revealed. The task adds a demand-arrival
  axis beside the frozen order-control task, which reveals all orders at reset.
- Tabular Q scores **271.1/0.70**, +44.9 over the best fixed recipe
  (226.2/0.60). Forecast-aware scores 281.7/0.80 and the schedule oracle
  316.2/0.90; Q is not the strongest policy, and that is reported explicitly.
- Add the `benchmark-v12` runner and a deterministic expected summary.
- Freeze `factory-v0.12` as **standard** because H1–H6 pass; the success target
  230 was calibrated in the pilot, and the formal seeds are fresh.
- Add the nonlinear planning follow-up (0106): an MLP transition model and a
  sequence-value head on three-bridge triage. The MLP CEM improves to 296/0.40
  over the linear 186/0.20, but remains far below true CEM 452/1.00; H3/H4 fail.
  The nonlinear line is closed at this budget; no benchmark change.
- `factory-v0.11`, `factory-v0.10`, `factory-v0.9`, `factory-v0.8`, and
  `factory-v0.7` remain immutable.

## [0.12.0] — 2026-11-29

0.12.0 is the route-control release. It freezes `factory-v0.11` as a
spatial-control **challenge** beside the immutable `factory-v0.7`–`factory-v0.10`.

- Add the junction route-control task (0105): a shared ore stream feeds a
  junction belt that routes to a short ingot branch or a higher-value gear
  branch. The agent uses the canonical `ROTATE` action; a seeded branch-price
  schedule provides episode variation.
- Capacity-aware routing scores **732.0/0.80**, alternating 721.6/0.70, and the
  rollout oracle 752.6/0.80, versus the best fixed route 528.0/0.00.
- Tabular Q scores 641.6/0.20: it closes the fixed-route gap but misses the
  0.60 success gate. Frozen as a **challenge**; H3 is not lowered.
- Add the `benchmark-v11` runner and a deterministic expected summary.
- `factory-v0.10` (generic merge family), `factory-v0.9`, `factory-v0.7`, and
  `factory-v0.8` remain immutable.

## [0.11.0] — 2026-11-29

0.11.0 is the merge-family release. It freezes `factory-v0.10` beside the
immutable `factory-v0.7`, `factory-v0.8`, and `factory-v0.9`.

- Add the generic merge-family task (0104): train on straight layouts + a
  shared-assembler merge + a 3:1 shared-furnace merge; test on the held-out 2:1
  shared furnace. A count/sum MPNN with raw counts/ratios, no queue formula,
  reaches held-out R² **0.489**, MAE 1.419, relative MAE **0.051**.
- Queue-linear reference 0.089; raw queue reference 0.131; mean MPNN 0.331.
- Freeze the task as **standard** for the generic count/sum baseline; the mean
  MPNN is the challenge diagnostic. This is compositional interpolation, not
  zero-shot; `factory-v0.7` remains the zero-shot challenge.
- Add the `benchmark-v10` runner and a contract-based expected summary that
  pins gates, seeds/sample counts, and deterministic queue/sklearn metrics.
- `factory-v0.9` (queue-aware merge composition), `factory-v0.7`, and
  `factory-v0.8` remain immutable.

## [0.10.0] — 2026-11-29

0.10.0 is the merge-composition release. It freezes `factory-v0.9` beside the
immutable `factory-v0.7` and `factory-v0.8`.

- Add the queue-aware merge-composition task (0103): train on straight layouts
  plus the shared-assembler merge; test on the held-out shared-furnace merge.
  A one-dimensional queue-feature calibration reaches held-out relative MAE
  **0.095** (MAE 2.619; label mean 27.62), versus CNN 0.367 and entity MPNN
  1.030. The raw queue reference is 0.131.
- Freeze the task as **standard** for the queue-aware baseline; the generic
  CNN/MPNN are challenge diagnostics. R² is negative because the shift variance
  is small; relative MAE is the registered metric.
- Add the `benchmark-v09` runner and a contract-based expected summary that
  pins the deterministic queue/sklearn metrics and gates. Torch scores are
  recorded but not compared exactly.
- `factory-v0.7` (path-shift standard, merge-topology challenge) and
  `factory-v0.8` (detection standard, POMDP challenge) remain immutable.

## [0.9.2] — 2026-11-29

0.9.2 is a check-only patch. It makes the `factory-v0.7` expected-summary check
contract-based: gates, dataset/seed counts, and the deterministic queueing
reference are compared; CNN/MPNN scores are recorded but not compared exactly,
because Torch CPU kernels vary across runners. No benchmark task, split, result,
or source behavior changed.

## [0.9.1] — 2026-11-29

0.9.1 is a CI-only patch. It fixes the `factory-v0.7` tag-triggered check by
installing the optional CPU Torch extra before the spatial benchmark. No
benchmark assets, results, expected summaries, or source behavior changed;
`factory-v0.7` remains frozen and `v0.9.0` assets are unchanged.

## [0.9.0] — 2026-11-29

0.9.0 is the spatial-tier release. It freezes `factory-v0.7` beside the
immutable `factory-v0.8`; the spatial tier was delayed after the 0099 H2
failure and then redesigned around unseen path geometry and merge topology.

- Add opt-in spatial topologies: bent lines, wall-gap paths, a shared-furnace
  merge, and a shared-assembler merge. The default world hash is unchanged.
- Freeze **path-shift** as a standard task: train on straight lines, test on
  bent/wall layouts. The CNN drops 0.140 mean R² (0.973 → 0.832); the entity
  MPNN retains 0.988 (0.987/0.989). The best tabular model reaches 0.423.
- Freeze **merge-topology** as a challenge: train on straight lines, test on
  shared-furnace/shared-assembler merges. All learned models miss the new
  bottleneck; the best learned mean shift R² is −86.5. A scripted steady-state
  queueing reference reaches max relative MAE 0.131, so the task is solvable.
- Add the `spatial-v07` runner, compact expected summary, and tag-triggered CI
  check. The expected-summary check reports zero mismatches.
- Supersede the 0099 large/random layout-shift candidate: those shifts kept the
  same straight-line production graph and did not create a real OOD gap.
- `factory-v0.8` (fault tier) and earlier benchmarks remain immutable.

## [0.8.0] — 2026-11-28

0.8.0 is the fault-tier release. It freezes `factory-v0.8` beside the immutable
`factory-v0.6`; the spatial grammar candidate remains unfrozen.

- Add stochastic fault detection (0100): 4,800 noisy sensor-window samples,
  5.0% positive, 48 unique onsets; MLP 0.823 balanced, ECE 0.012; GBDT
  0.745/0.028. Frozen as a **standard** task with a hidden sensor view.
- Add POMDP preventive maintenance (0101): hidden wear, a latent per-episode
  wear rate, seeded hazard, continue/inspect/repair, and a model-based particle
  filter. The filter scores 176.0 net / 0.60 success, tying periodic maintenance
  at 176.8 / 0.95; the +10 control-gain gate fails by 0.8. The true-wear oracle
  is 193.5 (+17.5 headroom); learned tabular Q is 131.0/0.15. Frozen as a
  **challenge**; H3/H4 are not lowered.
- Add the combined `benchmark-v08` runner and expected summary; the check
  reports zero mismatches.
- The spatial layout-shift candidate did not pass its seeded formal large/random
  OOD gate (0099): CNN base 0.967; large/random gaps 0.015/−0.017. No
  `factory-v0.7` freeze; the spatial task remains a separate diagnostic.
- Add the local-view crew communication result (0096): negative on the current
  layout (local no-report 28.4/0.92 vs local report 17.2/0.72).

## [0.7.0] — 2026-11-28

0.7.0 is the sequential-crew challenge release. It freezes `factory-v0.6` beside
the immutable `factory-v0.5`; it is Phase 1 of the uncertain-repair line.

- Add deterministic two-crew sequential repair: five targets, six actions,
  shared observation, 500 ticks, mission-completion success.
- Freeze `factory-v0.6` as a challenge: H1 +21.6 and H2 1.00 pass, but BC
  9.2/0.20 and Q 0.0/0.00 fail H3/H4. H4 is not lowered.
- Add the `sequential-crew` runner with expected-summary checks, tests, and a
  tag-triggered CI check.
- 0093 (3 targets) and 0094 (4 targets) are negative H1 results; only 0095
  (5 targets) is frozen.
- Phase 2 communication and stochastic faults/POMDP are deferred.

## [0.6.0] — 2026-11-27

0.6.0 is the assembly-edge release. It freezes `factory-v0.5` beside the
immutable `factory-v0.4` coverage suite; it does not change the default world.

- Add the opt-in assembly-edge production tree: per-assembler recipe state,
  component logistics, and `INGOT + COMPONENT -> GEAR` (2 gears in the task).
  Add a two-feed assembly cell and `factory.assembly.control.v1`; the formal
  pilot is positive (Q 460 vs random 429, always gear 260). Add
  `factory.assembly.plan.v1`; CEM 428 vs oracle 430, frontload 410, random 373.
- Add `factory.assembly.bom.v1`, a short-horizon gear-output forecast under
  decision noise; GBDT R² 0.503 vs linear 0.343, all gates pass.
- Add `factory.assembly.recipe_intervention.v1`, a paired counterfactual
  recipe-switch task; GBDT R² 0.944 and +1.62 of +2.00 oracle decision gain.
- Freeze `factory-v0.5`, the 0.6.0 assembly suite: four tasks, `assembly-suite`
  CLI, expected summary, zero-mismatch check, and full CI workflow. Demand
  uncertainty, layout splits, and logged-data causal identification are
  documented follow-ups. `factory-v0.4` remains immutable.

## [0.5.0] — 2026-11-27

0.5.0 is the coverage release. It freezes `factory-v0.4` beside the immutable
`factory-v0.3` core; it does not add a world mechanic.

- Freeze `factory-v0.4`, the 0.5.0 coverage suite: eight tasks, public
  structured baselines, expected summary, and full CI check. Seven tasks pass;
  wired-cascade remains a diagnostic.
- Add public CNN, MPNN, GRU, and Transformer baselines in
  `src/fabline/harness/models/`.
- Add the `coverage-suite` runner, `--fast` smoke mode, and
  `--expected`/`--check-expected` regression checks.

## [0.4.0] — 2026-11-26

0.4.0 adds demand-driven production, seeded orders, order control/planning,
and freezes `factory-v0.3`. `factory-v0.2` remains immutable.

- Add a compact relative-geometry Q baseline for decentralized triage. It is
  negative: compact Q, the old state, and the ensemble all score 616/0.40
  against oracle 764/1.00 (0081).

- Add a tabular centralized-critic, decentralized-actor baseline. It is also
  negative: CTDE scores 248/0.00, below local greedy 532/0.20 (0082). The
  local-policy line is retired; the task remains an oracle/scripted debug
  surface.

- Add a ridge delta transition model for triage planning. It fits one-step
  transitions (MSE 0.0182 vs copy 0.0695) but fails in rollout: CEM 162/0.20
  vs true CEM 454/1.00 (0083).

- Add maintenance-risk calibration. It is mixed: diagnostics GBDT ECE 0.0054,
  but the full maintenance view is miscalibrated at ECE 0.0929 (0084). The
  calibration line is closed.

- Add an uncertainty-aware transition ensemble. Ensemble disagreement is
  informative (Spearman 0.320) and improves CEM from 166/0.20 to 184/0.40, but
  remains far below true CEM 442/1.00 (0085).

- Add a two-step transition model. It improves CEM from 162/0.20 to 188/0.40,
  but still misses true CEM 442/1.00 (0086). The linear transition line is
  closed.

- Add a generative layout/recipe feasibility audit. It is negative: only 7
  unique line sequences and diversity 0.080 across 1,300 lines (0087). The
  current content cannot support a meaningful generative pilot.

- Add a reproducible cross-task efficiency table: 45k world ticks/s, with
  fit/predict time, artifact size, and peak memory for 10 model rows (0088).
  It is descriptive, not a leaderboard.

- Add headless viewer QoL: `fabline replay-browser` and `fabline task-cards`,
  plus both paths in `fabline wizard`. Read-only and no new dependency.

- Start the 0.4.0 demand-driven production scope. The opt-in production mix
  produces gear or component; the pilot is mixed (component 186 vs gear 150,
  no schedule gap), so the order stream is next (0089).

- Add seeded order control: value 289.8, tabular Q 280.2, random 226.4; all
  gates pass on fresh seeds (0090).

- Add order planning: CEM matches the oracle at 292.4, EDF 263.8; all gates
  pass on fresh seeds (0091).

- Add BC/PPO baselines on order control: negative at 10k steps (BC 249.8,
  PPO 169.0 vs random 243.2); scripted value 272.5 and Q 259.5 remain stronger
  (0092).

- Draft the `factory-v0.3` freeze review: 12 proposed headline tasks (v0.2 core
  plus order control and order planning); production mix and RL are diagnostics.

- Freeze `factory-v0.3`: 12 headline tasks, full expected-summary check with zero
  mismatches. `factory-v0.2` remains immutable.

- Add the 0.4.0 coverage review: orders supply the decision the recipe mix
  lacked; standalone production mix and BC/PPO are diagnostics/negative. The
  Phase 1b assembly edge is the leading 0.5.0 candidate.

## [0.3.0] — 2026-11-24

0.3.0 adds the planning, calibration, and causal decision surfaces, freezes
`factory-v0.2`, and adds a stdlib wizard. `factory-v0.1` remains immutable.

- Freeze `factory-v0.2`: 10 headline tasks on 159 core episodes plus triage
  planning, fault-onset calibration, and causal entity removal.

- Add a stdlib `fabline wizard` for smoke, dataset, shared-suite, benchmark,
  and result-summary workflows. It previews commands and supports `--dry-run`.

- Add counterfactual entity-removal prediction: target GBDT R² 0.910 vs
  type-only −0.300 (0079).

- Add fault calibration: top-4 GBDT balanced 0.950, ECE 0.008; base views at
  majority (0078).

- Add decentralized private-view triage as a debug task: global 748, local
  greedy 460, private Q 582; success 0.47 (0077). It is deferred from the
  frozen benchmark because the local-success gate is open.

- Add triage planning: true CEM 454 = oracle; learned value model 166;
  planning positive, world-model negative (0076).

## [0.2.0] — 2026-11-24

P3 production decisions and the public multiview contract. The frozen
`factory-v0.1` benchmark is unchanged.

- Add the 0.1.2 coverage review and next-slice recommendation.
- Add crew repair scheduling with travel: earliest-deadline-first 260 vs
  impact-only 62.4; the original Q fails (156.4).
- Add deadline-aware Q: 253.2, 1.00 success, +117 over the old Q (0041).
- Add two-crew parallel repair coordination: 260 vs single-crew 60; Q 260;
  the formal assignment is easy (0042).
- Document a negative partial-view pilot: visibility is binary on the current
  layout (0043).
- Add a 40-seed robustness run for two-crew coordination: nearest 255.5,
  greedy 245, pooled Q 225.5, oracle 260; the coordination gain is robust, but
  the five-seed 0042 block was mildly optimistic (0044).
- Add crew recall and replanning: the survivor's recovery dispatch is worth
  +154 over no-replan (254 vs 100); nearest 254, greedy 259, tabular Q 144.0
  fails the 0.85 gate (0045).
- Add twin-line randomized crew layouts: oracle 441, greedy 419, nearest 361,
  tabular Q 217; the layout adds a real assignment gap but Q fails H4 (0046).
- Document a negative combination: recall/replanning on twin lines keeps the
  recovery gain (+240) but the oracle-greedy gap is +9, missing the +10 gate;
  Q fails; not promoted (0047).
- Add a compact layout-aware Q: 422 vs old Q 233 and oracle 442; mean gate
  passes, success 0.50 misses 0.60 (0048).
- Document a negative margin-aware Q pilot: slack bins fragment the table and
  drop to 340-384; not promoted (0049).
- Add a compact-Q ensemble: 430 vs oracle 448; success 0.50 misses 0.60; one
  aliased seed remains (0050).
- Document a negative visibility/communication pilot: radius is still binary on
  the twin-line layout and delayed reports add nothing; not promoted (0051).
- Add distributed-layout visibility/report task: local cost +98, delayed60 +54,
  all gates pass on the 48×24 spread layout (0052).
- Document a negative simultaneous multi-orphan pilot: both jobs aborting
  collapses to a one-bridge task; not promoted (0053).
- Add sequential survivor dispatch: recovery +342; nearest 438,
  greedy/aware/oracle 460; shallow, greedy matches oracle (0054).
- Add three-bridge survivor triage: oracle 456, greedy 378, nearest 284; all
  gates pass (0055).
- Add private-view comparison: shared local +40 and delayed60 +74 over private
  best; private nearest/aware 296 (0056).
- Add report-budget comparison: two reports match shared; one costs 42;
  private costs 32 more (0057).
- Document a negative one-report selection pilot: no scripted rule recovers the
  K=1 loss; bandwidth is binding (0058).
- Document a negative spread-layout triage pilot: greedy matches oracle (600);
  not promoted (0059).
- Document a mixed replacement handoff: oracle +20, best scripted −38; not
  promoted (0060).
- Document a negative pair-aware replacement pilot: no rule beats greedy
  (0061).
- Add three-crew initial assignment: three greedy 476, oracle 520, two oracle
  320; all gates pass (0062).
- Add three-crew recall/recovery: +156 over no-replan, three greedy 516,
  oracle 520; shallow (0063).
- Add asymmetric repair-cost triage: negative; greedy 386 matches oracle 386
  on fresh seeds (0066).
- Add random-topology triage: negative; random gap +4 vs spread +18; topology
  axis retired (0067).
- Add assembler recipe choice: buffer-aware 318 vs fast 278; myopic lookahead
  278; all gates pass (0070).
- Add recipe choice under a tight power budget: buffer-aware 314 vs fast 272;
  power-saver ties, headroom gating is worse; power adds no decision (0071).
- Add a blocking byproduct queue: purge-aware 302 vs fast 274; the purge action
  is the new decision (0072).
- Add a gear-contract board: board-aware 112 vs best fixed 90; oracle 122;
  all gates pass (0074).
- Add the multiview observation contract and view-arrival task interface:
  named views, view masks, fixed-width flatten, and episode-grouped splits.
- Add the P2 coverage review: coordination, visibility, and triage results;
  Q and visibility lines near saturation; third crew/replacement recommended.

## [0.1.2] — 2026-11-22

P1 wired power and preventive maintenance. The frozen `factory-v0.1` benchmark is
unchanged.

### Wired power

- opt-in wire-edge topology with loops, bridge/loop faults, and cascade-size
  prediction (0032);
- budgeted wire repair (0033) and timed repair (0034);
- preventive wire maintenance from a degradation warning (0035).

### Preventive maintenance

- machine-wear maintenance before the fault threshold (0037);
- maintenance-threshold selection (0038);
- pilot negatives for risk-score noise (0036) and contextual thresholds (0039).

### Tooling and docs

- new CLI commands: `wire-repair`, `wire-maintenance`, `preventive-fault`, and
  `preventive-threshold`;
- RFCs 0007–0009, ADRs 0017–0019, task and dataset cards.

## [0.1.1] — 2026-11-21

P0 model coverage after 0.1.0. The frozen `factory-v0.1` benchmark is unchanged.

### Prediction and calibration

- Brier, NLL, and ECE calibration metrics for the stochastic power benchmark.

### Partial observability

- deterministic feature-dropout, grid-fog, and delayed-observation adapters;
- masked feature-window throughput task with a single-frame and four-frame view.

### Architecture baselines

- sequence models on the masked-window task;
- grid CNN on clear and moving-fog views;
- end-to-end MPNN on the entity graph, against flattened and `graph_mp`
  baselines.

### Risk-sensitive control

- reliability-contract task under stochastic power;
- corrected episode sampling and a unique, interleaved evaluation design;
- replicated CVaR gain of roughly 13–17 points for a roughly 5-point mean
  premium. The task is a P0 benchmark candidate outside frozen `factory-v0.1`.

### Docs

- coverage map and P0 experiment summaries;
- Apache-2.0 code; CC-BY-4.0 docs, cards, and synthetic data.

## [0.1.0] — 2026-11-21

First public release candidate.

### Core

- deterministic factory world with fixed tick order, stable entity IDs, seeded
  generation, canonical state hashing, and exact replay validation;
- headless-first core with optional Torch, scikit-learn, and pygame extras;
- `factory-v0.1` frozen benchmark: 46 shared episodes, scenario splits,
  throughput, next-state, masked-grid, bottleneck, control, and
  control-dynamics tasks.

### Mechanics

- opt-in machine faults with wear, downtime, auto-repair, diagnostic sensors,
  fault prediction, repair, and recovery control;
- opt-in power grid with pre-placed generators, activity-gated demand,
  brownouts, power views, brownout prediction, and allocation control;
- seeded stochastic power variation for uncertain prediction and control.

### Tooling and docs

- `fabline` CLI for smoke, datasets, benchmarks, suites, rendering, demos,
  behavior cloning, faults, power, allocation, and replay validation;
- make targets for the same paths;
- task cards, dataset cards, ADRs, RFCs, and selected experiment summaries.

### License

Code: Apache-2.0. Documentation, benchmark cards, and synthetic datasets:
CC-BY-4.0. See `LICENSE`, `LICENSE-docs`, and `NOTICE`.

### Known limitations

- The frozen benchmark is small: 6 test and 6 shift episodes. CIs are wide.
- Some tasks are saturated; do not present them as hard benchmarks.
- Faults and power are opt-in and do not change `factory-v0.1`.
- The viewer is functional, not polished.
