# Selected experiments

These are selected experiment records from the FABLINE research log. They show
how the testbed is used for mechanics, tasks, and controls. Experiment IDs are
retained for provenance.

- [0008 — Opt-in machine faults](0008-fault-mechanic/summary.md) — wear, downtime,
  diagnostic sensors, and a fault-prediction debug task.
- [0009 — Repair and recovery](0009-fault-recovery/summary.md) — repair action and
  a two-action recovery environment.
- [0015 — Power grid](0015-power-grid/summary.md) — generators, brownouts, power
  views, and brownout prediction.
- [0016 — Power allocation](0016-power-allocation/summary.md) — priority
  scheduling under a tight generator budget.
- [0022 — Calibration on stochastic power](0022-calibration-stochastic-power/summary.md)
  — Brier, NLL, and ECE; calibration is not skill.
- [0024 — Masked feature window](0024-masked-window/summary.md) — 60% feature
  dropout; a 4-frame window recovers most of the lost R² for linear/GBDT.
- [0025 — Sequence baselines](0025-sequence-baselines/summary.md) — Transformer
  +0.078 over flat MLP, below the gate; GBDT remains strongest.
- [0026 — Grid CNN](0026-grid-cnn/summary.md) — CNN nearly solves the clear
  grid but is less fog-robust than the flattened MLP.
- [0027 — End-to-end MPNN](0027-graph-mpnn/summary.md) — relational structure
  transfers on the held-out combination; MPNN trails `graph_mp` by 0.09.
- [0028 — Reliability contract](0028-risk-contract/summary.md) — mean and CVaR
  select different targets; a sampling defect was later corrected in 0030.
- [0029 — Failure-dense contract](0029-risk-contract-dense/summary.md) — a harsher
  regime; it shares the sampling defect corrected in 0030.
- [0030 — Contract evaluation design](0030-contract-eval-design/summary.md) —
  unique interleaved seeds fix the train/test shift; clean CVaR gain +13.55
  [10.50, 16.95].
- [0031 — Contract confirmation](0031-contract-confirm/summary.md) — fresh-seed
  replication passes all gates: +17.05 CVaR [13.25, 21.15].
- [0032 — Wired cascade](0032-wired-cascade/summary.md) — graph_mp R² 0.431 vs
  vector 0.264 on wired-power cascade size.
- [0033 — Wire repair](0033-wire-repair/summary.md) — outage-ranked repair 260
  vs noop 79; Q 212 with zero wasted repairs.
- [0034 — Timed wire repair](0034-wire-repair-timed/summary.md) — Q matches
  outage-ranked repair 223.2; the repair-order gate fails.
- [0035 — Preventive wire maintenance](0035-wire-maintenance/summary.md) —
  early repair 260 vs reactive 185.6; Q learns prevention.
- [0036 — Risk-score pilot](0036-risk-score-pilot/summary.md) — pilot negative;
  score noise barely changes the preventive decision; not promoted.
- [0037 — Preventive machine maintenance](0037-preventive-fault/summary.md) —
  threshold 250 vs noop 200; Q is unstable and H2 fails.
- [0038 — Maintenance-threshold selection](0038-preventive-threshold/summary.md)
  — threshold bandit 250 vs per-step Q 178.
- [0039 — Contextual threshold pilot](0039-context-threshold-pilot/summary.md) —
  pilot negative; only +5 over the best fixed arm.
- [0040 — Crew scheduling](0040-crew-schedule/summary.md) — deadline-aware
  repair 260 vs impact-only 62; the original Q fails (156).
- [0041 — Deadline-aware Q](0041-crew-q/summary.md) — 253.2, 1.00 success,
  +117 over the old Q.
- [0042 — Two-crew coordination](0042-multi-crew/summary.md) — two crews 260
  vs single-crew 60; the formal assignment is easy. See 0044 for the 40-seed
  robustness check.
- [0043 — Partial-view pilot](0043-partial-view-pilot/summary.md) — pilot
  negative; visibility is binary on the current layout.
- [0044 — Crew seed robustness](0044-crew-robustness/summary.md) — 40 seeds:
  nearest 255.5, greedy 245, Q 225.5, oracle 260; the gain is robust but the
  five-seed block was mildly optimistic.
- [0045 — Crew recall and replanning](0045-crew-replan/summary.md) — recovery
  +154 over no-replan; nearest 254, greedy 259, Q 144.0 fails H4.
- [0046 — Twin-line crew layouts](0046-crew-layouts/summary.md) — oracle 441,
  greedy 419, nearest 361, Q 217; the layout adds a real assignment gap.
- [0047 — Recall/replanning on twin lines](0047-crew-replan-layouts/summary.md)
  — recovery +240, but oracle-greedy +9 misses H3; Q fails; not promoted.
- [0048 — Compact layout-aware Q](0048-crew-layout-q/summary.md) — 422 vs old
  Q 233 and oracle 442; mean gate passes, success 0.50 misses 0.60.
- [0049 — Margin-aware Q pilot](0049-margin-q-pilot/summary.md) — pilot
  negative; slack bins fragment the table; not promoted.
- [0050 — Compact Q ensemble](0050-crew-layout-ensemble/summary.md) — 430 vs
  oracle 448; success 0.50 misses 0.60; one aliased seed remains.
- [0051 — Visibility pilot](0051-visibility-pilot/summary.md) — pilot
  negative on twin-line; radius still binary, delayed reports add nothing.
- [0052 — Distributed visibility](0052-crew-visibility/summary.md) — spread
  layout: local cost +98, delayed60 +54, all gates pass.
- [0053 — Multi-orphan pilot](0053-multi-orphan-pilot/summary.md) — pilot
  negative; simultaneous job aborts collapse to a one-bridge task; not
  promoted.
- [0054 — Sequential survivor](0054-crew-multi-orphan/summary.md) — recovery
  +342; nearest 438, greedy/aware/oracle 460; shallow, greedy matches oracle.
- [0055 — Three-bridge triage](0055-crew-triage/summary.md) — oracle 456,
  greedy 378, nearest 284; all gates pass.
- [0056 — Private views](0056-crew-private/summary.md) — shared local +40 and
  delayed60 +74 over private best; private nearest/aware 296.
- [0057 — Report budget](0057-crew-budget/summary.md) — 2 reports match shared;
  1 report −42; private −32 more; all gates pass.
- [0058 — Report-rule pilot](0058-report-rule-pilot/summary.md) — pilot
  negative; no K=1 rule recovers the bandwidth loss; not promoted.
- [0059 — Spread-triage pilot](0059-spread-triage-pilot/summary.md) — pilot
  negative; greedy matches oracle (600); not promoted.
- [0060 — Replacement handoff](0060-crew-replacement/summary.md) — oracle +20,
  best scripted −38; H2 fails; not promoted.
- [0061 — Pair-policy pilot](0061-pair-policy-pilot/summary.md) — pilot
  negative; no pair rule beats greedy; not promoted.
- [0062 — Three-crew assignment](0062-crew-three/summary.md) — three greedy
  476, oracle 520, two oracle 320; all gates pass.
- [0063 — Three-crew recall](0063-crew-three-replan/summary.md) — recovery
  +156; three greedy 516, oracle 520; shallow.
- [0066 — Asymmetric repair-cost triage](0066-crew-costs/summary.md) — negative;
  greedy matches oracle on fresh seeds; the pilot's +52 did not replicate.
- [0067 — Random-topology triage](0067-crew-topology/summary.md) — negative;
  random gap +4 vs spread +18; the topology axis is retired.
- [0070 — Assembler recipe choice](0070-recipe-choice/summary.md) — positive;
  buffer-aware 318 vs fast 278; myopic lookahead 278.
- [0071 — Recipe under power](0071-recipe-power/summary.md) — robust;
  buffer-aware 314 vs fast 272; power state adds no decision.
- [0072 — Byproduct queue](0072-recipe-byproduct/summary.md) — positive;
  purge-aware 302 vs fast 274; the purge action is the decision.
- [0074 — Contract board](0074-contract-board/summary.md) — positive;
  board-aware 112 vs best fixed 90; oracle 122.
- [0076 — Triage planning](0076-planning-triage/summary.md) — true planning
  positive (454 = oracle); learned value model negative.
- [0077 — Decentralized triage](0077-decentralized/summary.md) — local/global
  +288; private Q +122 but success 0.47.
- [0078 — Fault calibration](0078-fault-calibration/summary.md) — top-4 GBDT
  balanced 0.950, ECE 0.008; base views at majority.
- [0079 — Counterfactual removal](0079-causal-removal/summary.md) — target
  GBDT R² 0.910 vs type-only −0.300.

- [0081 — Compact Q for decentralized triage](0081-decentralized-compact-q/summary.md) — negative; compact Q and ensemble 616/0.40, equal to the old state.

The current frozen benchmark is documented separately in
[`benchmarks/factory-v0.2/card.md`](../../benchmarks/factory-v0.2/card.md);
`factory-v0.1` remains available for provenance.

- [0082 — Centralized critic, decentralized actors](0082-decentralized-ctde/summary.md) — negative; CTDE 248/0.00 vs local greedy 532/0.20; local-policy line retired.

- [0083 — Transition-model planning](0083-transition-planning/summary.md) — negative; one-step MSE 0.0182, CEM 162/0.20 vs true 454/1.00.

- [0084 — Maintenance-risk calibration](0084-maintenance-calibration/summary.md) — mixed; diagnostics GBDT ECE 0.0054, full view 0.0929.

- [0085 — Uncertainty-aware transition ensemble](0085-transition-ensemble/summary.md) — mixed; single 166/0.20, ensemble 184/0.40, true CEM 442/1.00.

- [0086 — Two-step transition planning](0086-transition-two-step/summary.md) — mixed; two-step 188/0.40 vs single 162/0.20, true CEM 442/1.00.

- [0087 — Generative feasibility audit](0087-generative-audit/summary.md) — negative; 7 unique line sequences, diversity 0.080.

- [0088 — Efficiency table](0088-efficiency-table/summary.md) — public cross-task cost table; 45k ticks/s; descriptive.

- [0089 — Production-mix pilot](0089-production-mix/summary.md) — mixed; component 186 vs gear 150; no schedule gap.

- [0090 — Order control](0090-order-control/summary.md) — positive; value 289.8, Q 280.2, random 226.4; all gates pass.

- [0091 — Order planning](0091-order-planning/summary.md) — positive; CEM = oracle 292.4, EDF 263.8; all gates pass.

- [0092 — Order-control RL](0092-order-rl/summary.md) — negative; BC 249.8, PPO 169.0 vs random 243.2.

- [0093 — Sequential crew repair](0093-sequential-crew/summary.md) — negative on task validity; H1 +4.8 below +10; no freeze.

- [0094 — Sequential crew redesign (4 targets)](0094-sequential-crew-redesign/summary.md) — negative on task validity; H1 +6.8 below +10; no freeze.

- [0095 — Sequential crew redesign (5 targets)](0095-sequential-crew-5target/summary.md) — valid; challenge; H1 +21.6, H2 1.00; H3/H4 fail; frozen as `factory-v0.6`.

- [0096 — Local-view crew communication](0096-crew-communication/summary.md) — negative; local no-report 28.4/0.92 vs report 17.2/0.72; no freeze.

- [0097 — Layout-shift pilot](0097-layout-shift-pilot/summary.md) — mixed; random shift generalizes, large/obstacle layouts collapse; no freeze.

- [0098 — Layout-shift CNN follow-up](0098-layout-shift-cnn/summary.md) — superseded by 0099; unseeded CNN numbers are not freeze evidence.

- [0099 — Layout-shift formal block](0099-layout-shift-formal/summary.md) — negative on H2; CNN base 0.967; large/random gaps 0.015/−0.017; no freeze.

- [0100 — Stochastic fault detection](0100-stochastic-fault/summary.md) — positive; MLP 0.823 balanced, ECE 0.012; frozen as a standard `factory-v0.8` task.

- [0101 — POMDP preventive maintenance](0101-pomdp-maintenance/summary.md) — mixed/negative on control gain; belief filter 176.0/0.60 vs periodic 176.8/0.95; frozen as a `factory-v0.8` challenge.

- [0102 — Spatial path-shift and merge-topology](0102-spatial-v07/summary.md) — path-shift standard (CNN gap 0.140, MPNN retention 0.988); merge-topology challenge (learned R² −86.5; queue reference 0.131); frozen as `factory-v0.7`.

- [0103 — Queue-aware merge composition](0103-merge-composition/summary.md) — positive; queue-linear held-out relative MAE 0.095 vs CNN 0.367 and MPNN 1.03; frozen as the standard `factory-v0.9` task.

- [0104 — Generic bottleneck learning on a merge family](0104-generic-bottleneck/summary.md) — positive; count/sum MPNN held-out R² 0.489, relative MAE 0.051, no queue formula; frozen as the standard `factory-v0.10` task.

- [0105 — Junction route control](0105-junction-route/summary.md) — challenge; capacity-aware 732/0.80 vs fixed 528/0.00; tabular Q 642/0.20; frozen as `factory-v0.11`.

- [0106 — Nonlinear planning](0106-nonlinear-planning/summary.md) — mixed/negative; nonlinear transition CEM 296/0.40 vs linear 186/0.20 and true 452/1.00; line closed at this budget.

- [0107 — Dynamic order arrivals](0107-order-arrivals/summary.md) — positive; tabular Q 271.1/0.70 vs fixed 226.2/0.60; forecast-aware 281.7/0.80; frozen as the standard `factory-v0.12` task.

- [0108 — Root-cause diagnosis](0108-root-cause/summary.md) — positive; graph MLP 0.6625 top-1 vs flat 0.294, prior 0.156, downstream 0.319; frozen as the standard `factory-v0.13` task.

- [0109 — Edge recovery](0109-edge-recovery/summary.md) — positive; logistic AUROC 0.914 / AP 0.835 vs correlation 0.874 / 0.784; frozen as the standard `factory-v0.14` task.

- [0110 — Adaptive intervention selection](0110-active-intervention/summary.md) — positive; active-low AUROC 0.834 / AP 0.776 vs random 0.772 / 0.701; frozen as the standard `factory-v0.15` task.

- [0111 — Latent-confounder robustness](0111-latent-confounder/summary.md) — positive; GBDT 0.800 AUROC / 0.681 AP, correlation fooled at 0.510; frozen as the standard `factory-v0.16` task.

- [0112 — Latent-edge recovery](0112-latent-edge/summary.md) — positive; combined GBDT 0.975 AUROC / 0.911 AP vs correlation 0.918 / 0.680; frozen as the standard `factory-v0.17` task.

- [0113 — Latent-cluster recovery](0113-latent-cluster/summary.md) — positive; combined MLP 0.852 ARI / 0.8125 exact vs correlation 0.764 / 0.725; frozen as the standard `factory-v0.18` task.

- [0114 — Joint-action BC on sequential crews](0114-crew-joint-bc/summary.md) — negative; joint BC 0.0/0.04 vs assigned 33.6/1.00; H2/H3 fail; `factory-v0.6` stays a challenge.

- [0115 — Larger-budget PPO on order control](0115-order-rl-100k/summary.md) — negative; PPO100k 247.3/1.00 vs random 243.2, BC 257.2, Q 259.5; H1/H3 fail; PPO closed at 100k.

- [0116 — Rollout-ranked two-crew assignment](0116-crew-ranker/summary.md) — positive but shallow; ranker 260.0/1.00 vs nearest 255.5, greedy 245.0, oracle 260.0; no benchmark freeze.

- [0117 — Rollout ranker on twin-line layouts](0117-crew-layout-ranker/summary.md) — mixed; ranker 448.0/0.60 matches oracle, beats greedy 427.0, but H3 success 0.85 is unattainable (oracle 0.60); no freeze.

- [0118 — Splitter/merger layout grammar](0118-layout-grammar/summary.md) — positive feasibility; 368–1,407 unique valid layouts per configuration; no benchmark freeze.

- [0119 — Token-level layout generation](0119-layout-generation/summary.md) — negative; order-3 n-gram parse 3.0–5.5%, validity 0.5–2.5% vs random grammar 100%; n-gram line closed.

- [0120 — Grammar-aware layout actions](0120-layout-actions/summary.md) — positive baseline; frequency policy 100% valid, unique 0.44/0.54, novelty 0.273/0.380; biased control collapses; no freeze.

- [0121 — GRU token layout generation](0121-layout-gru/summary.md) — negative; GRU parse 48.5–63%, validity 29.5–43.5% vs random grammar 100%; unconstrained neural token generation closed.

- [0122 — Neural rewrite-action layout policy](0122-layout-action-neural/summary.md) — positive baseline; neural 100% valid, unique 0.525/0.705, novelty 0.295/0.355; no freeze.

- [0123 — Maximum-throughput conditional layout generation](0123-layout-conditional/summary.md) — positive functional baseline; frequency success 0.455–0.630 vs random 0.160–0.440, oracle 1.000; no freeze.

- [0124 — Neural conditional layout policy](0124-layout-conditional-neural/summary.md) — mixed/negative; mean success 0.535 vs frequency 0.516 (+0.019, gate +0.05); gear 16 regression and ingot-14 diversity loss; no freeze.

- [0125 — Layout-aware structural conditional policy](0125-layout-structural/summary.md) — positive baseline; mean success 0.785 vs frequency 0.546 (+0.239); more unique successes on every configuration; no freeze.

- [0126 — Graph/tree conditional layout policy](0126-layout-graph/summary.md) — positive baseline; mean success 0.8075 vs frequency 0.555 (+0.2525), matching/beating structural 0.800 without ancestor features; no freeze.

- [0127 — World split/merge throughput and backpressure audit](0127-junction-audit/summary.md) — splitter positive (52 gears, 488 blocked vs parallel 52/1390); merger mixed (36 gears, 2251 blocked); no freeze.

- [0128 — Fixed-downstream junction topology audit](0128-junction-task/summary.md) — scripted ceiling positive; split+merge 36 gears vs linear/merge-miners 26, random mean 29.3; no freeze.

- [0129 — Macro junction throughput ranker feasibility](0129-junction-ranking/summary.md) — negative; gear labels only 26/36 across 14 variants, blocked ticks 14 levels; macro ranker line closed.

- [0130 — World junction backpressure prediction](0130-junction-backpressure/summary.md) — positive diagnostic; graph MAE 18.94 vs mean 31.30, Spearman 0.864; 14 variants, no freeze.

- [0131 — Free-form junction control baseline audit](0131-junction-control/summary.md) — positive env baseline; scripted split 36, linear/merge 26, random mean 10.84; no freeze.

- [0132 — Junction control search efficiency audit](0132-junction-search/summary.md) — negative; CEM first 36 at episode 126 vs random 81, final 0/64 at 36; shallow-control line closed.

- [0133 — Build-order-aware junction control audit](0133-junction-order/summary.md) — positive; flow/interleave 31, reverse 28, random mean 9.04 (max 29); order effect 3 gears; no freeze.

- [0134 — Hidden-node identity recovery](0134-hidden-node/summary.md) — challenge; ARI 0.756, edge F1 0.738, exact 0.263, hidden count 0.313; H2/H4 fail; no freeze.

- [0135 — Count-aware hidden-node decoder](0135-hidden-count/summary.md) — positive; hybrid ARI 0.872, count 0.613, exact 0.550; frozen as `factory-v0.19` standard.

- [0136 — Overlapping hidden children audit](0136-hidden-overlap/summary.md) — challenge; edge F1 0.716, pair AP 0.650, count 0.200, exact 0.000; no freeze.

- [0137 — Factor/NMF hidden-overlap audit](0137-hidden-factor/summary.md) — negative; oracle-k factor F1 0.537–0.563 vs clique 0.738, estimated-k 0.378–0.415; low-rank line closed.

- [0138 — Oracle DAG residualization for overlapping hidden children](0138-hidden-residual/summary.md) — mixed; NMF oracle F1 0.789 vs clique 0.738, estimated F1 0.525, count 0.062, exact 0.050; no freeze.

- [0139 — Learned residualization for overlapping hidden children](0139-hidden-learned-residual/summary.md) — negative; observed-edge macro-F1 0.714, learned residual F1 0.404, count 0.025, exact 0.000; overlap line closed.

- [0140 — Full latent-graph feasibility audit](0140-hidden-graph/summary.md) — challenge; oracle skeleton F1 0.745, factor hidden→obs 0.622, hidden skeleton 0.000, exact 0.000; full-graph line closed.

- [0141 — PPO at 300k on order control](0141-order-ppo-300k/summary.md) — positive but shallow; PPO300k 259.45/1.00 vs random 243.2, BC 257.2, Q 259.5, value 272.5; all gates pass; no freeze.

- [0142 — Learned assignment with scripted control on sequential crews](0142-crew-assignment-bc/summary.md) — positive hybrid, partial; assignment BC 28.8/0.68 vs BC 9.2/0.20, assigned 33.6/1.00; no freeze.

- [0143 — Terrain-aware end-to-end sequential crews](0143-crew-terrain/summary.md) — positive terrain diagnostic; terrain 27.2/0.68 vs frozen 14.8/0.28, assigned 33.6/1.00; no freeze.

- [0144 — Learned acquisition for active intervention](0144-active-learned/summary.md) — negative; learned AUROC 0.800 vs random 0.772, active-low 0.834; H2/H3 fail; line closed.

- [0145 — Value-of-information acquisition](0145-active-voi/summary.md) — negative near-tie; VOI 0.8331 vs active-low 0.8336, random 0.7718; H3 fails; line closed.

- [0146 — Sixteen-node active intervention scale](0146-active-scale/summary.md) — positive scale diagnostic; active-low 0.8161 vs random 0.7788, oracle 0.8392; gain +0.037; no freeze.

- [0147 — Value-of-information acquisition at 16 nodes](0147-active-scale-voi/summary.md) — negative; VOI 0.8081 vs random 0.7788 (+0.0293), active-low 0.8161; H2/H3 fail; line closed.

- [0148 — Three-crew shared repair kits pilot](0148-shared-kit-pilot/summary.md) — pilot negative/ceiling; greedy matches 2-kit oracle (326); radius-10 greedy 250 vs oracle 254; not promoted.

- [0149 — Sequential three-crew shared repair bay](0149-shared-sequential/summary.md) — positive task audit; assigned 84.4/1.00, 3-slot 126.8, slot gap 42.4; no learned baseline; no freeze.

- [0150 — Factored per-crew BC on the shared repair bay](0150-shared-bc/summary.md) — negative; factored BC 23.6/0.36 vs single 26.8/0.28, assigned 84.4/1.00; H3/H4 fail; line closed.

- [0151 — Learned assignment with scripted slot control](0151-shared-assignment/summary.md) — positive hybrid; 46.0/0.88 vs single 26.8/0.28, factored 23.6/0.36, assigned 84.4/1.00; all gates pass.

- [0152 — Centralized-state factored Q pilot](0152-shared-q-pilot/summary.md) — pilot negative; Q 0.0/0.00 vs assigned 84.4/1.00; not promoted.

- [0153 — Centralized assignment critic on the shared bay](0153-shared-critic/summary.md) — mixed; critic 37.6/0.84 vs hybrid 46.0/0.88, assigned 84.4/1.00; H4/H5 fail.

- [0154 — Per-step slot critic on the shared bay](0154-shared-slot/summary.md) — positive hybrid; 75.6/1.00 vs assigned 84.4/1.00, hybrid 46.0/0.88; all gates pass.

- [0155 — Combined assignment + slot critic pilot](0155-shared-combined-pilot/summary.md) — pilot negative; 64.8/0.68 vs slot critic 75.6/1.00; distribution shift; not promoted.

- [0156 — Co-trained slot critic pilot](0156-shared-cotrain-pilot/summary.md) — pilot negative; 62.4/0.80 vs slot critic 75.6/1.00; not promoted.

- [0157 — Learned movement on the shared bay](0157-shared-movement/summary.md) — positive hybrid; 80.8/1.00 vs assigned 84.4/1.00, slot critic 75.6/1.00; all gates pass.

- [0158 — Shared-bay 40-seed stability block](0158-shared-stability/summary.md) — stable; assigned 90.9/1.00, movement 88.7/1.00, slot critic 87.25/1.00; all gates pass.

- [0159 — Local-view shared repair bay](0159-shared-local/summary.md) — positive audit; local assigned 69.6/0.80 vs full oracle 84.4/1.00, gap 14.8; no freeze.

- [0160 — Learned local movement on the shared bay](0160-shared-local-movement/summary.md) — positive baseline; 69.6/0.80 at parity with local assigned; all gates pass.

- [0161 — Learned local assignment on the shared bay](0161-shared-local-assignment/summary.md) — negative; 30.8/0.48 vs local assigned 69.6/0.80, local greedy 53.6/0.68; line closed.

- [0162 — Shared report memory pilot](0162-shared-report-pilot/summary.md) — pilot control; local assigned stays 69.6/0.80 across report ages 50–200; not promoted.

- [0163 — Per-crew report channel](0163-shared-report-channel/summary.md) — positive audit; report greedy 53.6/0.68 vs union 69.6/0.80, full 84.4/1.00; communication cost 16.0.

- [0164 — Centralized joint-report critic](0164-shared-reporter/summary.md) — negative; joint reporter 20.8/0.20 vs report greedy 53.6/0.68; line closed.

- [0165 — Global drone waypoint task](0165-drone-waypoint/summary.md) — positive audit; PD 1.00 success/10.3105 score, hover/random 0; no learned policy.

- [0166 — Behavior cloning + DAgger on drone waypoint](0166-drone-bc/summary.md) — positive; BC 0.90/9.2723, DAgger 1.00/10.31046, PD 1.00/10.31046; all gates pass.

- [0167 — Local range/bearing drone waypoint](0167-drone-local/summary.md) — gates pass; local potential 0.70/7.2991 vs global oracle 0.75/7.7867, but target-only PD 0.85; not a sensing discriminator; no freeze.

- [0168 — Blocked-waypoint drone task](0168-drone-blocked/summary.md) — sensing-dependent; local potential 1.00/10.4665 vs target-only PD 0.05/0.7047, zero local collisions; no learned local policy; no freeze.

- [0169 — BC/DAgger on the blocked-waypoint task](0169-drone-block-bc/summary.md) — positive but saturated; BC 1.00/10.4665, DAgger 1.00/10.4665, teacher 1.00; DAgger adds no gain; no freeze.

- [0170 — Offset-gap drone task](0170-drone-gap/summary.md) — spatial task positive; local 1.00/10.3715 vs PD 0.15/1.6105; BC pilot saturated; no freeze.

- [0171 — Limited-data BC/DAgger on the offset-gap task](0171-drone-gap-bc/summary.md) — positive data-efficiency result; BC 0.60 → DAgger 1.00 with 5 teacher episodes; limited-data BC unstable; no freeze.

- [0172 — Target-search drone task](0172-drone-search/summary.md) — partial-observation task positive; search 1.00/10.3715, target hidden 20/20; BC pilot not promoted; no freeze.

- [0173 — Randomized-target search task](0173-drone-random-search/summary.md) — search task positive; sweep 1.00/10.3918, target hidden 20/20; no freeze.

- [0174 — BC/DAgger on randomized-target search](0174-drone-random-search-bc/summary.md) — BC 0.05 → DAgger 1.00; strongest world #2 separation; no freeze.

- [0175 — Frame-stack BC/DAgger on randomized-target search](0175-drone-random-search-frame-bc/summary.md) — 4-frame BC 0.50 (vs feedforward 0.05), frame-stack DAgger 1.00; no freeze.

- [0176 — Fixed-window GRU BC/DAgger on randomized-target search](0176-drone-random-search-gru-bc/summary.md) — 20-episode GRU BC 0.70 (matched frame-stack 0.15), GRU DAgger 1.00; no freeze.

- [0177 — Wind-shift robustness on randomized-target search](0177-drone-wind-search/summary.md) — nominal GRU BC 0.15 on wind, wind BC 0.85, wind DAgger 1.00; no freeze.

- [0178 — Multi-wind generalization on randomized-target search](0178-drone-multiwind-search/summary.md) — held-out x-axis: single BC 0.00, multi BC 0.925, DAgger 1.00; diagonal challenge 0.15/0.50; no freeze.

- [0179 — Multi-direction wind training](0179-drone-multidirection-search/summary.md) — mixed BC: x-axis 0.60, diagonal 0.475; DAgger 1.00 on both; no freeze.

- [0180 — True online GRU on randomized search](0180-drone-online-gru/summary.md) — negative at matched budget; BC 0.00, DAgger 0.45 vs fixed-window 0.70/1.00; no freeze.

- [0181 — Two-drone, two-target search](0181-drone-multitarget/summary.md) — multi-agent task audit positive; sweep 1.00/10.3881, targets hidden 20/20; no learned joint policy; no freeze.

- [0182 — Centralized joint BC/DAgger on two-target search](0182-drone-multitarget-bc/summary.md) — joint BC 0.50 → DAgger 1.00; no freeze.

- [0183 — One-shot scout/follower report](0183-drone-report/summary.md) — report 1.00 vs no-report 0.00, one message; no learned reporter; no freeze.

- [0184 — Learned receiver for the one-shot report](0184-drone-report-bc/summary.md) — receiver BC 1.00, DAgger 1.00; saturated baseline; no freeze.

- [0185 — Partial-coordinate report](0185-drone-partial-report/summary.md) — target-x only; partial report 1.00 vs no-report 0.00; no learned receiver; no freeze.

- [0186 — Learned partial-coordinate receiver](0186-drone-partial-report-bc/summary.md) — BC 0.00; DAgger 1.00, matching the teacher; no freeze.

- [0187 — Noisy partial-coordinate report](0187-drone-noisy-partial-report/summary.md) — noisy band 1.00 vs single line 0.65 vs no report 0.00; no freeze.

- [0188 — Learned noisy partial-coordinate receiver](0188-drone-noisy-partial-report-bc/summary.md) — BC 0.55 → DAgger 0.70 vs teacher 1.00; H3–H5 fail; line closed; no freeze.

- [0189 — Fixed-window GRU noisy receiver](0189-drone-noisy-partial-report-gru-bc/summary.md) — GRU BC 0.20 → DAgger 1.00, matching teacher; all gates pass; no freeze.

- [0190 — Moving-target delayed report](0190-drone-moving-report/summary.md) — lead 1.00 vs naive 0.00 with a 30-step delay; no learned receiver; no freeze.

- [0191 — Learned moving-target receiver](0191-drone-moving-report-bc/summary.md) — BC 1.00, matching the teacher; saturated baseline; no freeze.

- [0192 — Moving-target delay sweep](0192-drone-moving-delay-sweep/summary.md) — lead 1.00 and naive 0.00 at delays 0–90; null delay-sensitivity result; no freeze.

- [0193 — Fast moving-target delay regime](0193-drone-moving-delay-regime/summary.md) — lead 1.00→0.45 across delays 0→90; delay now matters; no freeze.

- [0194 — Learned receiver at long delays](0194-drone-moving-delay-bc/summary.md) — DAgger 0.80/0.50 vs lead 0.60/0.45; H1 mis-specified; no freeze.

- [0195 — Bouncing-target delayed report](0195-drone-bouncing-report/summary.md) — reported velocity needed after bounce; lead 1.00 vs stale 0.00; no freeze.

- [0196 — Learned bouncing-target receiver](0196-drone-bouncing-report-bc/summary.md) — BC 1.00, slightly faster than teacher; saturated baseline; no freeze.

- [0197 — Bouncing-target speed sweep](0197-drone-bouncing-speed-sweep/summary.md) — velocity report needed at speed ≥0.6; stale 0.00 above 0.5; no freeze.

- [0198 — Cross-speed learned bouncing receiver](0198-drone-bouncing-speed-bc/summary.md) — in-distribution 1.00; cross-speed mean 0.01; negative generalization; no freeze.

- [0199 — Multi-speed learned bouncing receiver](0199-drone-bouncing-multispeed-bc/summary.md) — train speeds + 0.7/0.9 at 1.00; held-out 0.3 fails; mixed; no freeze.

- [0200 — Dense-speed learned bouncing receiver](0200-drone-bouncing-dense-bc/summary.md) — DAgger 1.00 at all 17 speeds on fresh seeds; all gates pass; no freeze.

- [0201 — Bouncing-target delay × speed grid](0201-drone-bouncing-delay-speed-grid/summary.md) — lead 1.00 in 24/25 cells; only 0.85 at speed 1.0/delay 60; no freeze.

- [0202 — Cost-aware report precision](0202-drone-report-precision/summary.md) — learned reporter matches oracle; net 8.3665 vs always-state 7.3665; all gates pass; no freeze.

- [0203 — Noisy partial-observation report precision](0203-drone-noisy-report-precision/summary.md) — learned cost-aware reporter under ±1.0 position-only noise: net 8.3126 vs always-state 7.4126; all gates pass; no freeze.

- [0204 — Geometry-leak audit and leak-free noisy report precision](0204-drone-noisy-report-precision-leak-sweep/summary.md) — full view leaks target position via scout state; leak-free net falls 8.1126 → 6.9112 and loses to always-state at noise 10; all gates pass; no freeze.

- [0205 — Leak-free report-precision threshold sweep and calibration](0205-drone-leak-free-threshold-sweep/summary.md) — no single threshold spans noise; validation calibration helps high noise but loses 0.70 net at noise 1–2; all gates pass; no freeze.

- [0206 — Validation-size scaling and cutoff calibration](0206-drone-validation-calibration/summary.md) — 256-seed full-cutoff calibration never loses to fixed 0.20, gains +0.40/+0.80 at noise 10/12, matches oracle at noise 0; all gates pass; no freeze.

- [0207 — Crossing-swap separation task](0207-drone-crossing-swap/summary.md) — sep-aware task success 1.00/0 violations/min sep 9.94 vs independent 0.00/1.00/0.005; all gates pass; no learned baseline; no freeze.

- [0208 — Learned separation baseline on crossing-swap](0208-drone-crossing-swap-bc/summary.md) — BC 0.10/0.55 violations; DAgger round 2 0.95/0 violations/min sep 9.90; all gates pass; no freeze.

- [0209 — Geometry-shift robustness of the learned separation policy](0209-drone-crossing-swap-robustness/summary.md) — DAgger interior shifts 0.90/0 violations; boundary lanes 0.55/0.40 with 0 violations; teacher 1.00 all; all gates pass; no freeze.

- [0210 — Geometry-coverage DAgger for crossing-swap separation](0210-drone-crossing-swap-coverage/summary.md) — coverage DAgger 1.00/0 violations on all six variants vs control 0.55/0.40 boundary; teacher 1.00; all gates pass; no freeze.

- [0211 — Factored local-observation separation policy](0211-drone-crossing-swap-local-bc/summary.md) — 11-feature per-drone local view; BC 0.65/0.35 violations; DAgger round 2 0.90/0 violations/min sep 9.77; all gates pass; no freeze.

- [0212 — Geometry-shift robustness of the factored local policy](0212-drone-crossing-swap-local-robustness/summary.md) — local DAgger 0.85–1.00 across six variants with 0 violations, no coverage training; centralized control 0.55/0.40 edges; all gates pass; no freeze.

- [0213 — Local sensor-range sweep and transfer](0213-drone-crossing-swap-sensor-sweep/summary.md) — retrained local DAgger 0.95–1.00 / 0 violations at ranges 20–100; range-60 transfer 0.00 at 20 and 0.35 at 80/100; all gates pass; no freeze.

- [0214 — Range-augmented local separation training](0214-drone-crossing-swap-range-augmented/summary.md) — one augmented local DAgger 1.00 / 0 violations at every mask 20–100 vs range-60 control 0.00 at 20 and 0.20 at 80/100; all gates pass; no freeze.

- [0215 — Separation-threshold safety-margin sweep](0215-drone-crossing-swap-threshold-sweep/summary.md) — threshold 8 teacher 1.00/local 0.85; threshold 10 0.85/0.65; threshold 12 0.20/0.00; independent fails all; all gates pass; no freeze.

- [0216 — Canonical collision-swap task audit](0216-drone-collision-swap/summary.md) — opt-in canonical collision radius 1; independent collides 1.00 and dies; separation-aware 1.00/0 collisions/min sep 9.94; all gates pass; no freeze.

- [0217 — Collision-radius safety-margin sweep](0217-drone-collision-swap-radius-sweep/summary.md) — independent collides 1.00 at radii ≥0.5; teacher/local DAgger 1.00/0.90 through radius 8, 0.95/0.80 at 10, break at 12; all gates pass; no freeze.

- [0218 — Four-drone canonical collision crossing task audit](0218-drone-collision-crossing/summary.md) — 4-drone antipodal crossing; independent collides 1.00/dies; all-pairs separation-aware 1.00/0 collisions/min sep 7.81; all gates pass; no freeze.

- [0219 — Shared local-view BC/DAgger on four-drone collision crossing](0219-drone-collision-crossing-local-bc/summary.md) — **mixed/negative**: local DAgger 0.75 success / 0 collisions / min sep 5.96 vs teacher 0.95 / 9.85; local BC 0.15 success / 0.15 collisions; 3 gates fail; no freeze.

- [0220 — Four-drone corridor-swap canonical collision task audit](0220-drone-corridor-swap/summary.md) — settle-aware teacher resolves parked-neighbor settling; independent collides 1.00/dies; teacher 1.00/0 collisions/min sep 7.62; hover/random fail; all gates pass; frozen `drone-v0.1` untouched; no freeze.

- [0221 — Shared local-view BC/DAgger on four-drone corridor swap](0221-drone-corridor-swap-local-bc/summary.md) — positive: robust settle-7 teacher both 1.00/0 collisions/min sep 6.97; local BC 0.00 success/1.00 collisions; DAgger 1.00 success/score 10.4181 matches teacher; 11 gates pass; no freeze.

- [0222 — Geometry-shift robustness of the corridor local policy](0222-drone-corridor-swap-robustness/summary.md) — **mixed**: interior and edge_lane_low 1.00, edge_lane_high 0.85, zero collisions/min sep ≥4.57 on all six variants; H5 boundary-degradation gate fails (edge mean 0.925, gap 0.075); 8/9 gates pass; no freeze.

- [0223 — Geometry-coverage DAgger for the corridor local policy](0223-drone-corridor-swap-coverage/summary.md) — **mixed**: coverage DAgger 1.00 on all six training variants + lane held-outs (edge_high 0.60 → 1.00, edge mean 0.80 → 1.00) with zero collisions/min sep ≥6.51; heldout_compact_x 0.30 vs control 0.90; H6 held-out transfer fails (9/10 gates); no freeze.

- [0224 — Four-drone formation-convoy corridor task audit](0224-drone-formation-convoy/summary.md) — positive: formation teacher 1.00 task/world success / 0 collisions / 0 formation/corridor violations / min sep 9.43 / peak formation radius 8.85; independent collides 1.00/dies; generic separation-aware avoidance fails formation task (0.00 task, violations 1.00); hover/random fail; all 9 gates pass; no learned baseline; no freeze.

- [0225 — Shared local-view BC/DAgger on formation-convoy corridor](0225-drone-formation-convoy-local-bc/summary.md) — positive learned baseline + negative feature ablation: 17-feature local DAgger 1.00 task/world / 0 collisions / 0 violations / min sep 9.06 / score 10.3714 matches teacher; local BC fails 0.05 success/0.40 collisions; 20-feature phase-aware ablation also 1.00 but no benefit (min sep 8.59); 12/12 gates pass; no freeze.

- [0226 — Geometry-shift robustness of formation-convoy local policy](0226-drone-formation-convoy-robustness/summary.md) — **mixed**: lane/formation-radius shifts 0.90–1.00 success / 0 collisions / 0 violations; travel shifts keep zero collisions/min sep ≥5.60 but break formation constraint (wide_travel task 0.50, far_travel 0.00; peak 12.53/16.16); H6 fails (9/10 gates); no freeze.

- [0227 — Travel-span coverage DAgger for formation-convoy policy](0227-drone-formation-convoy-coverage/summary.md) — positive: coverage DAgger 1.00 task/world / 0 collisions / 0 violations / min sep ≥7.82 on all four training travel variants + three held-out travel shapes; control travel mean 0.4833, coverage BC 0.00; all 10 gates pass; no freeze.

- [0228 — Local observation-noise robustness of formation-convoy policy](0228-drone-formation-convoy-noise/summary.md) — **mixed**: clean DAgger 1.00 at noise 0–0.02, 0.80 at 0.05, 0.05 at 0.1, 0.00 at 0.2; noisy 48-episode BC/DAgger max-noise task 0.45/0.60 vs clean 0.00 (H5/H6 pass) but all-level robust gates H7/H8 fail due collisions/violations (8/10 gates); RFC 0052 noise contract deterministic; no freeze.

- [0229 — Fixed-window history filtering under local observation noise](0229-drone-formation-convoy-noise-history/summary.md) — **negative/mixed**: 4-frame stack BC/DAgger max-noise task 0.30/0.60 vs single-frame 0.60/0.70; stack formation violations 0.40–0.70; H3–H6 fail (4/8 gates); no freeze.

- [0230 — Actuation-delay contract and formation-convoy delay sweep](0230-drone-formation-convoy-delay/summary.md) — **mixed**: RFC 0053 deterministic queue/replay exact; teacher 1.00 through delay 25, breaks at 30; local DAgger 1.00 through 15, 0.90/violations 0.10 at 20, fails 25–30; local BC fails all; H6 fails (8/9 gates); no freeze.

- [0231 — Four-drone moving-formation convoy task audit](0231-drone-moving-formation/summary.md) — positive: moving-formation teacher 1.00 task/world success / 0 collisions / 0 formation/corridor violations / min sep 9.94 / peak formation radius 9.88; independent collides 1.00; generic separation-aware avoidance 0.00 task / 1.00 violations; hover/random fail; all 9 gates pass; no learned baseline; no freeze.

- [0232 — Shared local-view and phase-aware BC/DAgger on moving-formation convoy](0232-drone-moving-formation-local-bc/summary.md) — positive learned local-view baseline + neutral feature ablation: 17-feature local DAgger 1.00 task/world success / 0 collisions / 0 violations / min sep 9.90 / score 10.2617 matches moving teacher; local BC fails 0.00 success/0.80 collisions; 20-feature phase-aware ablation also 1.00 (min sep 10.00, score 10.2615) but no meaningful gain; all 12 gates pass; no freeze.

- [0233 — Geometry and target-velocity robustness of moving-formation local policy](0233-drone-moving-formation-robustness/summary.md) — **mixed/negative**: default/small-formation/slow-target 1.00, but lane shifts lose collisions (low 0.15/0.85 collisions, high 0.70/0.30), travel shifts fail collisions+formation constraints, large formation 0.65/0.35 collisions, fast target 0.00/1.00 collisions, reverse timeout, vertical corridor violation 1.00; mean BC 0.0000 vs DAgger 0.4091; teacher 1.00 all, independent 0.00/collisions 1.00 all; H5–H8 fail (7/11 gates); no retune; no freeze.

- [0234 — Geometry and target-velocity coverage DAgger for moving-formation policy](0234-drone-moving-formation-coverage/summary.md) — positive coverage recovery + held-out transfer: coverage DAgger 1.00 on 14/15 variants and 0.95 on large_formation (0.05 formation violations, 0 collisions); mean coverage 0.9967 vs control 0.4733 and coverage BC 0.0233; all four held-out variants 1.00; teacher 1.00 all, independent 0.00/collisions 1.00 all; all 13 gates pass; no freeze.

- [0235 — Local observation-noise robustness of moving-formation policy](0235-drone-moving-formation-noise/summary.md) — **mixed**: clean DAgger 1.00 at noise 0–0.02/0.10, 0.95 at 0.05, 0.50 at 0.20; noisy DAgger 0.75–0.80 with 0.15 collisions/0.10 violations all levels (H6 passes, H8 fails); noisy BC 0.40–0.70 with violations up to 0.60 (H5/H7 fail); 7/10 gates pass; no retune; no freeze.

- [0236 — Moving-formation actuation-delay sweep](0236-drone-moving-formation-delay/summary.md) — **mixed**: teacher 1.00/0/0 through delay 20, 0.95 at 25, breaks at 30; local DAgger 0.95 at delay 0–3, 1.00 at 5, 0.95 at 8–10, 0.85 at 12, 0.75/0.20 collisions at 15, 0.65/0.30 formation violations at 20 (peak 11.69), fails 25–30; local BC 0.00/0.05; H6 fails, 8/9 gates pass; no retune; no freeze.

- [0237 — Delay-augmented DAgger for moving-formation policy](0237-drone-moving-formation-delay-coverage/summary.md) — positive delay recovery + held-out transfer: delayed DAgger 1.00 task/world / 0 collisions / 0 violations at every delay 0–20 including held-out {1,3,5,10,15} (min sep ≥9.62, peak ≤10.39); robust mean 1.00 vs control 0.905 vs delayed BC 0.46; high-delay mean 1.00 vs control 0.80; fails 25–30; all 12 gates pass; no freeze.

- [0238 — Moving-formation wind robustness and wind-augmented DAgger](0238-drone-moving-formation-wind/summary.md) — **mixed**: wind DAgger 1.00 task/world / 0 collisions / 0 violations on all nine variants (five x-axis training winds + four held-out y/diagonal winds); control all mean 0.7444 / nonzero 0.7250; wind BC 0.0222; H3 default control (0.90/0.10 collisions) and H9 nonzero improvement (+0.275 < +0.30) fail; 10/12 gates pass; no retune; no freeze.

- [0239 — Velocity-aware local observation for moving-formation extrapolation](0239-drone-moving-formation-velocity/summary.md) — **negative feature gain**: 17-feature local and 19-feature velocity-aware DAgger both mean 0.6125 on unseen-velocity extrapolation; local 0.35/velocity 0.60 on fast (1.5,0), local 1.00/velocity 0.85 on vertical (0,0.4), local 0.10/velocity 0.00 on reverse (-1.2,0); H7/H8 fail, 8/10 gates pass; no retune; no freeze.

- [0240 — Extrapolation-velocity coverage DAgger for moving formation](0240-drone-moving-formation-velocity-coverage/summary.md) — positive: coverage DAgger trained on 11 base + four extrapolation velocities reaches 1.00 task/world / 0 collisions / 0 violations on all 9 evaluated variants (including all four held-out velocities); coverage extrapolation mean 1.00 vs control 0.6625; coverage BC 0.0333; all 12 gates pass; no retune; no freeze.

- [0241 — Noise-augmented extrapolation-velocity coverage DAgger for moving formation](0241-drone-moving-formation-noise-coverage/summary.md) — **mixed**: 8/11 gates pass (H5/H7/H8 fail); noisy-coverage DAgger raises high-noise mean success 0.00 → 0.88 and keeps default/fast at 1.00 across all noise levels, but vertical/reverse/slow held-out variants retain 0.30–0.45/0.15–0.20/0.05–0.15 formation violations (reverse noise-0.2 collision 0.10, min sep 0.85) and clean transfer regresses (zero-noise mean 0.84 vs control 0.99); noisy BC 0.12 at high noise; no retune; no freeze.

- [0242 — Action-conditioned drone control-dynamics prediction](0242-drone-control-dynamics/summary.md) — **positive task audit / linear-saturated**: all 7 gates pass; linear test MSE 0.000164 vs copy 0.000896 (ratio 0.183), cosine 0.999780 vs 0.998745, action sensitivity 0.009892; MLP weaker (MSE 0.0327); shift linear MAE/cosine beat copy but MSE tied/slightly worse (0.002871 vs 0.002848); replay exact; no retune; no freeze.

- [0243 — Offline recovery-flight-log control for moving formation](0243-drone-moving-formation-flight-log/summary.md) — **positive offline control**: all 10 gates pass; recovery-log BC (30 episodes cycling perturbation levels `{0,0.5,1.0,1.5}`, 63,736 rows, zero online student queries) reaches 1.00 task/world / 0 collisions / 0 violations / min sep 9.45 / score 10.2619 vs teacher 10.2618; clean-log BC 0.00 (0.85 collisions), row-matched clean BC 0.35 (0.65 collisions); replay exact; no retune; no freeze.

- [0244 — Offline recovery-flight-log velocity coverage for moving formation](0244-drone-moving-formation-flight-log-coverage/summary.md) — **mixed**: 8/10 gates pass (H5/H6 fail); recovery-log BC lifts 9-variant mean success from clean 0.0222 / row-matched 0.0000 to 0.5333 (extrap 0.6000, held-out 0.3625) and default to 0.95, but hard held-out variants remain unsafe (`heldout_fast_extrap` 0.15 with 0.85 collisions; `heldout_vertical_extrap` 0.45 task / 1.00 world with 0.25 formation + 0.50 corridor violations; `heldout_reverse_extrap` 0.05 with 0.20 collisions/0.50 formation; default 0.05 collisions); replay exact; no retune; no freeze.

- [0245 — 2×-budget offline recovery-flight-log velocity coverage for moving formation](0245-drone-moving-formation-flight-log-coverage-scale/summary.md) — **mixed**: 8/10 gates pass (H5/H6 fail); 2× recovery budget lifts 9-variant mean success from clean 0.0111 / row-matched 0.0000 to **0.9000** (extrap 0.8875, held-out 0.8875); six variants 1.00, held-out vertical 0.95 with 0.05 corridor violation, reverse variants 0.55 (0.05 collision/0.05 formation, min sep 0.96) and 0.60 (timeouts, min sep 1.09); replay exact; no retune; no freeze.

- [0246 — Reverse-weighted offline recovery-flight-log velocity coverage for moving formation](0246-drone-moving-formation-flight-log-coverage-reverse/summary.md) — **negative/mixed**: 8/10 gates pass (H5/H6 fail); reverse weighting drops mean recovery success to **0.6111** (below 0245 uniform 0.9000), with fast/vertical variants 0.60, extrap_reverse_fast 0.10 (0.90 collisions) and heldout_reverse 0.00 (1.00 collisions), only default/very-slow/slow-mid 1.00; clean/matched 0.0000; replay exact; no retune; no freeze.

- [0247 — Combined geometry and sensor-range coverage DAgger for crossing-swap](0247-drone-crossing-swap-geometry-range/summary.md) — **positive**: all 10 gates pass; one local-view policy trained across 6 geometries × 5 ranges reaches **0.9833 mean** across the 6×3 eval grid (all 18 combos ≥0.95, zero violations, min sep ≥8.64; range-mismatch 0.9875) vs control 0.3583 (range-mismatch 0.0542) and augmented BC 0.2306; closes world #2 item 55; replay exact; no retune; no freeze.
- [0248 — Event-focused nonlinear drone control-dynamics prediction](0248-drone-event-dynamics/summary.md) — **mixed**: 9/11 gates pass (H7/H8 fail); event-rich in-distribution event hybrid reaches test MSE **0.00977** vs linear 0.15179 and copy 0.24627 (event MSE 0.02034 vs 0.24184; non-event 0.000237 vs copy 0.001569); unseen-wind shift overall 0.03818 beats copy 0.24808/linear 0.15547 but event ratio 0.314× misses 0.25×; unseen-speed shift 0.10796 beats copy 0.12935 but loses to linear 0.09166 and non-event degrades to 0.08703; replay exact; no retune; no freeze.

The `factory-v0.19` card is in
[`benchmarks/factory-v0.19/card.md`](../../benchmarks/factory-v0.19/card.md).This is a chronological index; the summary is the authoritative record. Entries are pointers, not current-status claims.
