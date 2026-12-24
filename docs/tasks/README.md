# Task cards

Each task has a card describing its phenomenon, contract, data, metrics,
baselines, and pitfalls. A task is not part of a frozen benchmark until its card
is complete and its splits are audited.

## Frozen benchmark tasks

| Task | Benchmark | Status |
|---|---|---|
| [Order control](order-control.md) | `factory-v0.3` | frozen |
| [Order planning](order-planning.md) | `factory-v0.3` | frozen |
| [Reliability contract](power-contract.md) | `factory-v0.4` | frozen coverage |
| [Partial throughput](partial-throughput.md) | `factory-v0.4` | frozen coverage |
| [Wired cascade](power-cascade.md) | `factory-v0.4` | frozen diagnostic |
| [Crew repair scheduling](crew-scheduling.md) | `factory-v0.4` | frozen coverage |
| [Three-bridge survivor triage](crew-triage.md) | `factory-v0.4` | frozen coverage |
| [Preventive wire maintenance](power-wire-maintenance.md) | `factory-v0.4` | frozen coverage |
| [Assembler recipe choice](recipe-choice.md) | `factory-v0.4` | frozen coverage |
| [Maintenance-threshold selection](fault-preventive-threshold.md) | `factory-v0.4` | frozen coverage |
| [Assembly-edge production control](assembly-edge.md) | `factory-v0.5` | frozen |
| [Assembly-edge planning](assembly-planning.md) | `factory-v0.5` | frozen |
| [Assembly BOM forecast](assembly-bom.md) | `factory-v0.5` | frozen |
| [Assembly recipe intervention](assembly-intervention.md) | `factory-v0.5` | frozen |
| [Sequential crew repair](crew-sequential.md) | `factory-v0.6` | frozen challenge; assignment hybrid partial (0142) |
| [Sequential three-crew shared repair](crew-shared-sequential.md) | diagnostic | Phase 1 audit positive (0149); slot critic (0154) and movement (0157) positive; 40-seed stable (0158); line closed diagnostic (0066) |
| [Local-view shared repair bay](crew-shared-local.md) | diagnostic | Phase 2a valid (0159); movement parity (0160); assignment negative (0161); report memory control (0162); line closed diagnostic (0066) |
| [Per-crew report channel](crew-shared-report.md) | diagnostic | Phase 2c valid (0163); learned reporter negative (0164); line closed diagnostic (0066) |
| [Drone global waypoint](drone-waypoint.md) | world #2 diagnostic | task audit positive (0165); BC/DAgger positive (0166); no freeze |
| [Drone local waypoint](drone-local-waypoint.md) | world #2 diagnostic | local audit passes gates (0167), but PD 0.85 > local 0.70; not a sensing discriminator; no freeze |
| [Drone blocked waypoint](drone-blocked-waypoint.md) | world #2 diagnostic | sensing-dependent (0168): local 1.00 vs PD 0.05; BC/DAgger positive but saturated (0169); no freeze |
| [Drone offset-gap waypoint](drone-gap-waypoint.md) | `drone-v0.1` draft scope | spatial task positive (0170): local 1.00 vs PD 0.15; limited-data BC 0.60 → DAgger 1.00 (0171); selected for draft scope (RFC 0051/ADR 0098); no freeze |
| [Drone target search](drone-target-search.md) | world #2 diagnostic | target hidden beyond 30 units; search 1.00, hidden at reset 20/20 (0172); no freeze |
| [Drone randomized-target search](drone-random-search.md) | `drone-v0.1` draft scope | random target y; sweep 1.00 (0173); BC 0.05 → DAgger 1.00 (0174); 4-frame BC 0.50 (0175); 20-episode GRU BC 0.70 (0176); wind 0.15 → 1.00 (0177); multi-wind held-out 0.925 (0178); multi-direction DAgger 1.00 both (0179); true online GRU negative (0180); selected for draft scope (RFC 0051/ADR 0098); no freeze |
| [Drone two-target search](drone-multitarget-search.md) | world #2 diagnostic | two drones, two hidden targets; sweep 1.00 (0181); joint BC 0.50 → DAgger 1.00 (0182); no freeze |
| [Drone scout/follower report](drone-scout-report.md) | world #2 diagnostic | one-shot report; report 1.00 vs no-report 0.00 (0183); receiver BC/DAgger 1.00 (0184); no learned reporter; no freeze |
| [Drone partial-coordinate report](drone-partial-report.md) | world #2 diagnostic | target-x only; partial report 1.00 vs no-report 0.00 (0185); BC 0.00 → DAgger 1.00 (0186); no freeze |
| [Drone noisy partial-coordinate report](drone-noisy-partial-report.md) | `drone-v0.1` draft scope | ±1.8 x-noise; band 1.00 vs single 0.65 vs no-report 0.00 (0187); feed-forward BC 0.55 → DAgger 0.70 (0188); GRU BC 0.20 → DAgger 1.00 (0189); selected for draft scope (RFC 0051/ADR 0098); no freeze |
| [Drone moving-target delayed report](drone-moving-report.md) | world #2 diagnostic | moving target + 30-step delay; lead 1.00 vs naive 0.00 (0190); learned BC 1.00, saturated (0191); delay sweep flat 0–90 (0192); fast regime lead 1.00→0.45 (0193); learned long-delay DAgger 0.80/0.50 vs lead 0.60/0.45, H1 mis-specified (0194); no freeze |
| [Drone bouncing-target delayed report](drone-bouncing-report.md) | world #2 diagnostic | bounces at boundary; reported velocity; lead 1.00 vs stale 0.00/naive 0.00 (0195); learned BC 1.00, saturated (0196); speed sweep velocity needed ≥0.6 (0197); cross-speed learned receiver fails, mean 0.01 (0198); multi-speed training mixed, held-out 0.3 fails (0199); dense-speed DAgger 1.00 at all 17 speeds (0200); delay × speed grid lead 1.00 24/25 cells (0201); no freeze |
| [Drone cost-aware report precision](drone-report-precision.md) | world #2 diagnostic | position vs state report cost; oracle/learned net 8.3665 vs always-state 7.3665; always-position 0.50 (0202); no freeze |
| [Drone noisy partial-observation report precision](drone-noisy-report-precision.md) | world #2 diagnostic | noisy position-only decision view; learned net 8.3126 vs always-state 7.4126; always-position 0.50 (0203); full view leaks via scout state; leak-free net 7.1115 below always-state 7.4126 at noise 10 (0204); threshold tradeoff: no single threshold spans noise; 16-seed calibration mixed (0205); N=256 full-cutoff calibration stable, beats fixed 0.20 +0.40/+0.80 at noise 10/12 (0206); no freeze |
| [Drone crossing-swap separation](drone-crossing-swap.md) | world #2 task-layer separation diagnostic | head-on swap; sep-aware 1.00/0 violations/min sep 9.94 vs independent 0.00/1.00/0.005 (0207); BC 0.10 → DAgger 0.95/0 violations/min sep 9.90 (0208); geometry shifts: interior 0.90, boundary 0.55/0.40, 0 violations, teacher 1.00 (0209); coverage DAgger 1.00/0 violations on all six variants, coverage BC 0.10–0.35 (0210); factored local BC 0.65 → DAgger 0.90/0 violations/min sep 9.77 (0211); local policy geometry shifts 0.85–1.00/0 violations vs centralized control 0.55/0.40 edges (0212); sensor-range retrained 0.95–1.00/0 violations at 20–100, range-60 transfer 0.00 at 20 and 0.35 at 80/100 (0213); range-augmented local DAgger 1.00/0 violations at all masks 20–100 (0214); threshold sweep: sep8 teacher 1.00/local 0.85, sep10 0.85/0.65, sep12 0.20/0.00 (0215); combined geometry × sensor-range coverage DAgger positive: 6 geometries × 5 ranges training (90+2×90 episodes) reaches mean 0.9833 over 6×3 eval grid (all 18 combos ≥0.95, zero violations, min sep ≥8.64; range-mismatch 0.9875) vs default/range60 control 0.3583 (range-mismatch 0.0542) and augmented BC 0.2306, closes item 55, replay exact (0247); no freeze |
| [Drone canonical collision swap](drone-collision-swap.md) | `drone-v0.1` draft scope | opt-in collision radius 1; independent collides 1.00/dies/task 0.00; sep-aware 1.00/0 collisions/min sep 9.94; radius margin sweep: teacher/local DAgger 1.00/0.90 through 8, break at 12 (0216/0217); selected for draft scope (RFC 0051/ADR 0098); no learned collision baseline; no freeze |
| [Drone four-drone collision crossing](drone-collision-crossing.md) | world #2 multi-drone canonical collision diagnostic | 4-drone antipodal crossing; independent collides 1.00/dies; all-pairs sep-aware 1.00/0 collisions/min sep 7.81 (0218); learned local DAgger mixed/negative 0.75 success/0 collisions vs teacher 0.95, BC 0.15/0.15 collisions, 3 gates fail (0219); no freeze |
| [Drone four-drone corridor swap](drone-corridor-swap.md) | world #2 corridor collision diagnostic | 4-drone single-lane convoy swap; settle-aware all-pairs teacher resolves parked-neighbor settling; independent collides 1.00/dies; teacher 1.00/0 collisions/min sep 7.62 (0220); learned local DAgger 1.00 success/0 collisions/min sep 6.97 with robust settle-7 teacher, BC 0.00 success/1.00 collisions (0221); geometry robustness mixed: interior/edge_low 1.00, edge_high 0.85, zero collisions/min sep ≥4.57, H5 boundary-degradation gate fails (8/9 gates, 0222); geometry-coverage DAgger mixed: training variants + lane held-outs 1.00, edge_high 0.60 → 1.00, edge mean 0.80 → 1.00, zero collisions/min sep ≥6.51, heldout_compact_x 0.30 vs control 0.90, H6 transfer fails (9/10 gates, 0223); frozen `drone-v0.1` untouched; no freeze |
| [Drone four-drone formation convoy](drone-formation-convoy.md) | world #2 formation/corridor task audit | 4-drone rotating formation corridor swap with task-layer formation-radius ≤11 and corridor band ±20 constraints + canonical collision radius 1; formation teacher 1.00 task/world success / 0 collisions / 0 violations / min sep 9.43 / peak formation radius 8.85; independent collides 1.00/dies; generic separation-aware avoidance 0.00 task / 1.00 violations (world 0.25); hover/random fail; all 9 gates pass (0224); shared 17-feature local DAgger 1.00 task/world / 0 collisions / 0 violations / min sep 9.06 / score 10.3714 matches teacher, local BC fails 0.05 success/0.40 collisions, 20-feature phase-aware ablation gives no benefit (also 1.00, min sep 8.59), all 12 gates pass (0225); geometry robustness mixed: lane/formation-radius shifts 0.90–1.00 success / 0 collisions / 0 violations, travel shifts keep zero collisions/min sep ≥5.60 but break formation constraint (wide_travel task 0.50, far_travel 0.00; peaks 12.53/16.16), H6 fails (9/10 gates, 0226); travel-span coverage DAgger 1.00 task/world / 0 collisions / 0 violations / min sep ≥7.82 on four training travel variants + three held-out travel shapes, control travel mean 0.4833, coverage BC 0.00, all 10 gates pass (0227); local observation-noise robustness mixed: clean DAgger 1.00 at noise 0–0.02, 0.80 at 0.05, 0.05 at 0.1, 0.00 at 0.2; noisy 48-episode BC/DAgger max-noise task 0.45/0.60 vs clean 0.00 but all-level robust H7/H8 fail due collisions/violations (8/10 gates, RFC 0052, 0228); 4-frame noise-history stack negative/mixed: stack BC/DAgger max-noise task 0.30/0.60 vs single 0.60/0.70, stack formation violations 0.40–0.70, H3–H6 fail (4/8 gates, 0229); actuation-delay contract/sweep mixed: teacher 1.00 through delay 25, breaks at 30; local DAgger 1.00 through 15, 0.90/violations 0.10 at 20, fails 25–30; local BC fails all; H6 fails (8/9 gates, RFC 0053, 0230); frozen `drone-v0.1` untouched; no freeze |
| [Drone four-drone moving-formation convoy](drone-moving-formation.md) | world #2 moving-formation task audit + learned baseline + robustness + coverage | 4-drone moving-target formation convoy with formation-radius ≤11 and corridor band ±20 constraints + canonical collision radius 1; moving teacher 1.00 task/world success / 0 collisions / 0 violations / min sep 9.94 / peak formation radius 9.88; independent collides 1.00/dies; generic separation-aware avoidance 0.00 task / 1.00 violations; hover/random fail; all 9 gates pass (0231); shared 17-feature local DAgger 1.00 task/world / 0 collisions / 0 violations / min sep 9.90 / score 10.2617 matches teacher, local BC fails 0.00 success / 0.80 collisions; 20-feature phase-aware ablation also 1.00 (min sep 10.00, score 10.2615) but no meaningful gain; all 12 gates pass (0232); **mixed/negative robustness**: default/small-formation/slow-target 1.00, lane shifts lose collisions (low 0.15/0.85, high 0.70/0.30), travel fails collisions+formation constraints, large formation 0.65/0.35 collisions, fast target 0.00/1.00 collisions, reverse timeout, vertical corridor 1.00; mean BC 0.0000 vs DAgger 0.4091; teacher 1.00 all, independent 0.00/collisions 1.00 all; H5–H8 fail (7/11 gates, 0233); coverage DAgger positive: 1.00 on 14/15 variants and 0.95 on large_formation (0.05 formation violations, 0 collisions), mean coverage 0.9967 vs control 0.4733 and coverage BC 0.0233, all four held-out variants 1.00, teacher 1.00 all, independent 0.00/collisions 1.00 all, all 13 gates pass (0234); observation-noise robustness mixed: clean DAgger 1.00 at noise 0–0.02/0.10, 0.95 at 0.05, 0.50 at 0.20; noisy DAgger 0.75–0.80 with 0.15 collisions/0.10 violations all levels (H6 passes, H8 fails); noisy BC 0.40–0.70 with violations up to 0.60 (H5/H7 fail); 7/10 gates pass (RFC 0052, 0235); actuation-delay sweep mixed: teacher 1.00/0/0 through delay 20, 0.95 at 25, breaks at 30; local DAgger 0.95 at 0–3, 1.00 at 5, 0.95 at 8–10, 0.85 at 12, 0.75/0.20 collisions at 15, 0.65/0.30 formation violations at 20 (peak 11.69), fails 25–30; local BC 0.00/0.05; H6 fails, 8/9 gates pass (RFC 0053, 0236); delay-augmented DAgger positive: 1.00 task/world / 0 collisions / 0 violations at every delay 0–20 including held-out {1,3,5,10,15}, robust mean 1.00 vs control 0.905 vs delayed BC 0.46, high-delay mean 1.00 vs control 0.80, fails 25–30, all 12 gates pass (RFC 0053, 0237); wind robustness mixed: wind-augmented DAgger 1.00 task/world / 0 collisions / 0 violations on all nine variants (five x-axis training winds + four held-out y/diagonal winds), control all mean 0.7444 / nonzero 0.7250, wind BC 0.0222; H3 default control and H9 nonzero improvement (+0.275 < +0.30) fail, 10/12 gates pass (0238); velocity-aware observation extrapolation negative: 17-feature local and 19-feature velocity-aware DAgger both mean 0.6125 on unseen velocities; H7/H8 fail, 8/10 gates pass (0239); extrapolation-velocity coverage DAgger positive: 15-variant coverage (11 base + four extrapolation velocities, 75 teacher + 2×75 DAgger) reaches 1.00 task/world / 0 collisions / 0 formation+corridor violations on all 9 evaluated variants including four held-out velocities (min sep ≥6.94, peak ≤10.57), coverage extrapolation mean 1.00 vs control 0.6625 vs coverage BC 0.0333, all 12 gates pass (0240); noise-augmented extrapolation-velocity coverage DAgger mixed: 15 variants × noise {0,0.05,0.1,0.2}, 60 teacher + 2×60 DAgger lifts high-noise mean success 0.00 → 0.88 and keeps default/fast 1.00 across noise 0–0.2, but vertical/reverse/slow held-out variants retain formation violations/collisions (vertical 0.30–0.45, reverse 0.15–0.20 plus noise-0.2 collision 0.10/min sep 0.85, slow 0.05–0.15) and zero-noise mean regresses to 0.84 vs control 0.99; noisy BC 0.12 at high noise; H5/H7/H8 fail, 8/11 gates pass (0241); offline recovery-flight-log control positive: clean teacher labels on perturbed trajectories (30 episodes cycling action perturbation levels {0,0.5,1.0,1.5}, 63,736 rows, zero online student queries) reach 1.00 task/world / 0 collisions / 0 violations / min sep 9.45 / score 10.2619 vs teacher 10.2618, while clean 30-episode log BC is 0.00 (0.85 collisions) and row-matched 43-episode clean BC is 0.35 (0.65 collisions), all 10 gates pass (0243); offline recovery-flight-log velocity coverage mixed: 8/10 gates pass (H5/H6 fail), recovery-log BC lifts 9-variant mean success 0.0222 clean / 0.0000 matched → 0.5333 (extrap 0.6000, held-out 0.3625) and default to 0.95, but hard held-out variants remain unsafe (`heldout_fast_extrap` 0.15/0.85 collisions, `heldout_vertical_extrap` 0.45 task/1.00 world with 0.25 formation+0.50 corridor, `heldout_reverse_extrap` 0.05/0.20 collisions/0.50 formation; default 0.05 collisions), replay exact (0244); 2×-budget offline recovery-flight-log velocity coverage mixed: 8/10 gates pass (H5/H6 fail), recovery mean 0.9000 (clean 0.0111, matched 0.0000; extrap 0.8875, held-out 0.8875), six variants 1.00, held-out vertical 0.95 with 0.05 corridor, reverse 0.55/0.60 with collisions/formation/timeouts (min sep 0.96/1.09), replay exact (0245); reverse-weighted off/on recovery coverage **negative/mixed**: 8/10 gates (H5/H6 fail), mean drops to 0.6111 (below uniform 0.9000), fast/vertical 0.60, extrap_reverse_fast 0.10/0.90 collisions, heldout_reverse 0.00/1.00 collisions, only default/very-slow/slow-mid 1.00, clean/matched 0.0000 (0246); frozen `drone-v0.1` untouched; no freeze |
| [Drone action-conditioned control dynamics](drone-control-dynamics.md) | world #2 action-conditioned dynamics prediction | 4-drone 5-tick control-dynamics prediction (42 state + 40 action = 82 input → 42 target); positive task audit 7/7 gates; linear test MSE 0.000164 vs copy 0.000896 (ratio 0.183), cosine 0.999780 vs 0.998745, action sensitivity 0.009892; linear-saturated in-distribution, MLP weaker (MSE 0.0327); shift linear MAE/cosine beat copy but MSE tied/slightly worse; replay exact (0242); no freeze |
| [Drone event-focused nonlinear control dynamics](drone-event-dynamics.md) | world #2 event-focused nonlinear dynamics prediction | 4-drone event-rich 12×12 5-tick prediction (42 state + 40 action = 82 base; 130 pre-event features); **mixed** 9/11 gates (H7/H8 fail); event hybrid test MSE 0.009772 vs linear 0.151789 / copy 0.246273, event MSE 0.020339 vs 0.241844, non-event 0.000237 vs copy 0.001569; shift-wind hybrid all 0.038182 beats copy 0.248080 / linear 0.155465 but event ratio 0.314× misses 0.25×; shift-speed hybrid 0.107962 beats copy 0.129347 but loses to linear 0.091665 and non-event 0.087028; replay exact (0248); no freeze |
| [Terrain-aware sequential crews](crew-terrain.md) | diagnostic | terrain end-to-end positive but partial (0143); no freeze |
| [Path-shift throughput](path-shift.md) | `factory-v0.7` | frozen standard |
| [Merge-topology throughput](merge-topology.md) | `factory-v0.7` | frozen challenge |
| [Stochastic fault detection](stochastic-fault-detection.md) | `factory-v0.8` | frozen standard |
| [POMDP maintenance](pomdp-maintenance.md) | `factory-v0.8` | frozen challenge |
| [Queue-aware merge composition](merge-composition.md) | `factory-v0.9` | frozen standard |
| [Generic merge family](merge-family.md) | `factory-v0.10` | frozen standard |
| [Junction route control](junction-route.md) | `factory-v0.11` | frozen challenge |
| [Dynamic order arrivals](order-arrival.md) | `factory-v0.12` | frozen standard |
| [Root-cause diagnosis](root-cause.md) | `factory-v0.13` | frozen standard |
| [Edge recovery](edge-recovery.md) | `factory-v0.14` | frozen standard |
| [Layout grammar](layout-grammar.md) | future generative | feasibility positive (0118) |
| [Conditional layout](layout-conditional.md) | future generative | functional audit positive (0123); neural mixed (0124); structural positive (0125); graph positive (0126) |
| [Junction topology](junction-topology.md) | future world task | scripted ceiling positive (0128); macro ranker negative (0129); no freeze |
| [Junction backpressure](junction-backpressure.md) | future world task | positive diagnostic (0130); no freeze |
| [Junction control](junction-control.md) | future world task | env baseline positive (0131); search negative (0132); no freeze |
| [Junction build order](junction-order.md) | future world task | order-aware baseline positive (0133); no freeze |
| [Adaptive intervention selection](active-intervention.md) | `factory-v0.15` | frozen standard; learned acquisition negative (0144); VOI near-tie (0145) |
| [Sixteen-node active intervention](active-intervention-16.md) | diagnostic | positive scale result (0146); learned VOI negative (0147); no freeze |
| [Latent-confounder robustness](latent-confounder.md) | `factory-v0.16` | frozen standard |
| [Latent-edge recovery](latent-edge.md) | `factory-v0.17` | frozen standard |
| [Latent-cluster recovery](latent-cluster.md) | `factory-v0.18` | frozen standard |
| [Hidden-node identity recovery](hidden-node.md) | `factory-v0.19` | frozen standard (0135 decoder) |
| [Overlapping hidden children](hidden-overlap.md) | task-layer causal | challenge (0136); no freeze |
| [Full latent graph](hidden-graph.md) | task-layer causal | challenge (0140); line closed; no freeze |

## Diagnostic and legacy tasks

| Task | Phase | Status |
|---|---|---|
| [Throughput prediction](throughput.md) | core | diagnostic |
| [Next-state prediction](next-state.md) | core | saturated |
| [Masked grid prediction](masked-grid.md) | core | diagnostic |
| [Bottleneck classification](bottleneck.md) | core | diagnostic |
| [Line expansion control](control.md) | core | diagnostic |
| [Control dynamics](control-dynamics.md) | core | diagnostic |
| [Fault prediction](fault-prediction.md) | P1 | diagnostic |
| [Fault recovery](fault-recovery.md) | P1 | diagnostic |
| [Fault onset](fault-onset.md) | P1 | diagnostic |
| [Brownout prediction](power-brownout.md) | P1 | diagnostic |
| [Power allocation](power-allocation.md) | P1 | diagnostic |
| [Fault + power interaction](fault-power.md) | P1 | diagnostic |
| [Wire repair](power-wire-repair.md) | P1 | diagnostic |
| [Preventive machine maintenance](fault-preventive.md) | P1 | diagnostic |
| [Two-crew coordination](multi-crew.md) | P2 | debug |
| [Crew recall and replanning](crew-replan.md) | P2 | debug |
| [Twin-line crew assignment](crew-layouts.md) | P2 | debug |
| [Recall/replanning on twin lines](crew-replan-layouts.md) | P2 | negative |
| [Crew visibility and communication](crew-visibility.md) | P2 | debug |
| [Sequential survivor dispatch](crew-multi-orphan.md) | P2 | debug |
| [Replacement crew handoff](crew-replacement.md) | P2 | negative |
| [Three-crew assignment](crew-three.md) | P2 | debug |
| [Three-crew recall](crew-three-replan.md) | P2 | debug |
| [Asymmetric repair-cost triage](crew-triage-costs.md) | P2 | negative |
| [Random-topology triage](crew-topology.md) | P2 | negative |
| [Gear-contract board](contract-board.md) | P3 | diagnostic |
| [Triage planning](planning-triage.md) | P3 | frozen `factory-v0.2` |
| [Decentralized triage](crew-decentralized.md) | P3 | deferred |
| [Fault calibration](fault-calibration.md) | P3 | frozen `factory-v0.2` |
| [Maintenance calibration](maintenance-calibration.md) | P3 | mixed |
| [Counterfactual removal](causal-removal.md) | P3 | frozen `factory-v0.2` |
| [Production mix](production-mix.md) | P3 | diagnostic |
| [View arrival](view-arrival.md) | external | contract only |

## Adding a task

1. Copy [`../templates/task-card.md`](../templates/task-card.md).
2. Define the observation adapter(s), label/reward, termination, and split.
3. Add a trivial baseline and one strong baseline.
4. Add a test that the label/reward is deterministic and the split is disjoint.
5. Run the task on a small debug dataset and record the result.
6. Only then add it to a benchmark suite.
