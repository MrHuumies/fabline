# Coverage review — 0.19.0 (causal, multi-agent, RL, generative)

- **Status:** complete; scope recommendation
- **Date:** 2026-11-30
- **Scope:** experiments 0107–0117 and the frozen ladder through `factory-v0.18`
- **Related:** [coverage map](coverage-map.md),
  [`factory-v0.18`](../benchmarks/factory-v0.18/card.md),
  [0.8.0 review](coverage-review-0.8.0.md)

> **Current status.** This is a point-in-time review. The living coverage map is
> [`coverage-map.md`](coverage-map.md).

> **Follow-up (0134/0135).** Hidden-node identity recovery is implemented as
> [`factory.causal.hidden-node.v1`](tasks/hidden-node.md). The 0134 threshold
> decoder is a challenge (ARI 0.756, exact 0.263, count 0.313). The 0135
> count-aware decoder is standard under its protocol (ARI 0.872, count 0.613,
> edge F1 0.871, exact 0.550) and is frozen as `factory-v0.19`. Overlapping
> children are a challenge (0136: edge F1 0.716, exact 0.000, count 0.200);
> factor/NMF decoding is negative (0137: oracle-k F1 0.537–0.563 vs clique
> 0.738). Oracle DAG residualization is mixed (0138: NMF oracle F1 0.789, but
> estimated count 0.062 and exact 0.050). Learned residualization is negative
> (0139: residual F1 0.404, exact 0.000). The overlap line is closed. The full
> latent-graph audit is also a challenge (0140: oracle skeleton F1 0.745, factor
> hidden→obs 0.622, hidden skeleton 0.000, exact 0.000); the latent-graph line is
> closed. PPO at 300k is positive under its gates (259.45/1.00 vs BC 257.2,
> random 243.2) but shallow: it still trails value 272.5 and EDF 270.6 and ties
> Q 259.5. Learned assignment with scripted control is positive but partial
> (0142: 28.8/0.68 vs BC 9.2/0.20 and assigned 33.6/1.00). A terrain-aware
> end-to-end variant is also positive but partial (0143: 27.2/0.68 vs frozen
> 14.8/0.28 and assigned 33.6/1.00). Learned acquisition on active intervention
> is negative (0144: 0.800 AUROC vs active-low 0.834); the VOI variant ties
> active-low but does not beat it (0145: 0.8331 vs 0.8336). The 16-node active
> scale is positive for active-low (0146: 0.8161 vs random 0.7788, +0.037), but
> VOI at 16 nodes is negative (0147: 0.8081 vs active-low 0.8161). A one-shot
> 3-crew shared-kit task is a control (0148 pilot: greedy matches the 2-kit
> oracle; radius-10 greedy 250 vs oracle 254). The sequential shared repair bay
> is valid (0149: assigned 84.4/1.00, slot gap 42.4); factored BC is negative
> (0150: 23.6/0.36 vs single 26.8/0.28), but the assignment hybrid is positive
> (0151: 46.0/0.88). A naive factored-Q pilot collapsed (0152: 0.0/0.00), and a
> centralized assignment critic is mixed (0153: 37.6/0.84), but a per-step slot
> critic is positive (0154: 75.6/1.00); naive combined and co-trained policies
> are negative (0155: 64.8/0.68; 0156: 62.4/0.80), but learned movement is
> positive (0157: 80.8/1.00); the 40-seed block is stable (0158: assigned
> 90.9/1.00, movement 88.7/1.00, slot gap 25.15). Phase 2a local views are valid
> (0159: local assigned 69.6/0.80 vs full oracle 84.4/1.00, gap 14.8); learned
> local movement is at parity (0160: 69.6/0.80), but learned local assignment is
> negative (0161: 30.8/0.48), shared report memory is a control (0162), and the
> Phase 2c per-crew report channel is valid (0163: report greedy 53.6/0.68 vs
> union 69.6/0.80, communication cost 16.0), but the learned joint reporter is
> negative (0164: 20.8/0.20). The shared-bay method line is **closed as
> diagnostic** (ADR 0066); no freeze. World #2 (2D drones) MVP core is
> implemented for continuous physics/partial-view data; the global waypoint task
> audit is positive (0165: PD 1.00 success vs hover/random 0, replay exact), and
> BC/DAgger is positive (0166: BC 0.90, DAgger 1.00/10.31046 matching PD). The
> local 16-ray/obstacle audit passes its gates (0167: local 0.70 vs global
> oracle 0.75), but target-only PD is stronger at 0.85, so that layout is not
> sensing-dependent. The blocked-waypoint task fixes that (0168: local 1.00 vs
> target-only PD 0.05, zero local collisions), giving the first clean sensing
> diagnostic. BC/DAgger on it is positive but saturated (0169: BC 1.00/10.4665,
> DAgger 1.00/10.4665, teacher 1.00; no gain). The offset-gap wall (0170) is
> harder for target-only control (local 1.00 vs PD 0.15); full-data BC still
> saturates, but with five teacher episodes BC is 0.60 and DAgger recovers to
> 1.00 (0171). Limited-data BC is unstable, not a scaling law. The target-search
> task hides the target beyond 30 units (0172: search 1.00/10.3715, hidden at
> reset 20/20); full-data BC still saturates. With a randomized target, sweep is
> 1.00/10.3918, BC is 0.05, and DAgger recovers to 1.00 (0173/0174). A 4-frame
> stack lifts BC to 0.50 (0175); a 12-step GRU reaches 0.70 BC with 20 teacher
> episodes and 1.00 with one DAgger round ×10 (0176). The GRU is fixed-window;
> full-episode recurrence is not proven necessary. Under wind (0.4, 0), nominal
> GRU BC is 0.15, wind BC is 0.85, and wind DAgger is 1.00 (0177); this is one
> OOD vector, not general robustness. Multi-wind training reaches 0.925 on
> held-out x-axis magnitudes; diagonal is 0.15/0.50 (0178). Multi-direction BC
> is mixed (0.60 x-axis, 0.475 diagonal), but multi-direction DAgger reaches 1.00
> on both (0179). A true online hidden-state GRU is negative at the matched
> budget (0180: BC 0.00, DAgger 0.45); the fixed-window GRU remains stronger.
> The two-drone, two-target search audit is positive (0181: scripted sweep 1.00,
> targets hidden 20/20); centralized joint BC/DAgger is positive (0182: BC 0.50,
> DAgger 1.00). The scout/follower one-report task is positive (0183: report 1.00
> vs no-report 0.00, one message); the learned receiver is saturated at 1.00
> (0184). The partial-coordinate report (0185: target x only, blind searches y)
> is positive; its learned receiver fails with BC (0.00) but reaches 1.00 with
> two DAgger rounds, matching the teacher (0186). The noisy partial report
> (0187) adds bounded x-noise: band 1.00 vs single line 0.65 vs no report 0.00.
> The learned noisy receiver (0188) is mixed: BC 0.55, DAgger 0.70 vs teacher
> 1.00; H3–H5 fail. A fixed-window GRU (0189) resolves it: BC 0.20, DAgger 1.00,
> matching the teacher; history is necessary at this budget. The moving-target
> delayed report (0190) adds a constant-velocity target and a 30-step delay:
> lead 1.00 vs naive 0.00, with a tight 0.96 final distance. The learned
> moving-target receiver (0191) saturates at BC 1.00. The delay sweep (0192) is
> flat: lead 1.00 and naive 0.00 at delays 0–90, so the standard task tests
> motion prediction, not delay sensitivity. The fast regime (0193) makes delay
> matter: at velocity 1.8 and 600 steps, lead falls 1.00 → 0.95 → 0.60 → 0.45
> across delays 0/30/60/90, while naive stays 0.00. A learned receiver trained at
> delay 90 reaches DAgger 0.80/0.50 at delays 60/90, beating the lead's
> 0.60/0.45; H1 in 0194 was mis-specified, so that run is formally mixed. The
> bouncing-target delayed report (0195) adds a boundary turn and a reported
> velocity: lead 1.00 vs stale 0.00/naive 0.00; the reported velocity is needed
> after the turn. Its learned receiver (0196) saturates at BC 1.00. The speed
> sweep (0197) shows stale velocity works at 0.2/0.4, drops to 0.35 at 0.5, and
> fails at 0.6+, while lead stays 1.00 throughout. The cross-speed learned
> receiver (0198) reaches 1.00 at 0.6 but only 0.00–0.20 elsewhere; cross-speed
> generalization fails (mean 0.01). Multi-speed training (0199) reaches 1.00 at
> all train speeds and held-out 0.7/0.9, but 0.00 at held-out 0.3; cross mean
> 0.889. Dense 0.1-grid training (0200) reaches DAgger 1.00 at all 17 speeds on
> fresh seeds; the reporter remains scripted. The delay × speed grid (0201) keeps
> lead at 1.00 in 24/25 cells, with 0.85 only at speed 1.0/delay 60. The
> cost-aware report-precision task (0202) lets the scout choose position-only
> (cost 1) vs state (cost 3); the learned reporter matches the oracle at net
> 8.3665 vs always-state 7.3665. The noisy partial-observation version (0203)
> removes direct velocity and adds ±1.0 position noise across pre/post-bounce
> starts; the cost-aware learned reporter reaches net 8.3126 vs always-state
> 7.4126 vs oracle 8.4126. The 0204 audit finds the full 25-feature view leaks
> target position via scout state at fixed report range; the leak-free
> 3-feature view falls from net 8.1126 at noise 1.0 to 7.1115 at noise 10.0
> (below always-state 7.4126) and 6.9112 at noise 12.0. The 0205 threshold
> sweep finds no single threshold spans noise: t=0.3 matches oracle at noise 0,
> while t=0.05 beats always-state at noise 10–12; 16-seed validation
> calibration helps high noise but loses 0.70 net at noise 1–2. The 0206
> validation-size calibration uses 256 seeds and full cutoffs: it never
> regresses vs fixed 0.20, matches oracle at noise 0, gains +0.40/+0.80 at
> noise 10/12, and raises worst-noise net by +0.80 over N=16. The 0207
> crossing-swap task opens task-layer pairwise separation: separation-aware
> PD succeeds 1.00 with 0 violations and min separation 9.94 vs independent
> 0.00 / violations 1.00 / min sep 0.005; no canonical collision physics yet.
> The 0208 learned separation baseline shows BC fails (0.10 success, 0.55
> violations) while two DAgger rounds reach 0.95 success / 0 violations / min
> sep 9.90 / score 9.9476 vs teacher 1.00 / 0.00 / 9.94 / 10.4491. The 0209
> geometry audit shows interior shifts hold at 0.90 success / 0 violations,
> while boundary lanes degrade to 0.55/0.40 (still 0 violations); the teacher
> is 1.00 everywhere. Geometry-coverage DAgger (0210) trains across all six
> variants and reaches 1.00 success / 0 violations everywhere (min sep
> 8.85–10.25), while coverage BC remains 0.10–0.35. A factored shared
> per-drone local-observation policy (other masked outside 60) gets local BC
> 0.65 success / 0.35 violations and local DAgger 0.90 / 0 violations / min
> sep 9.77 (0211); trained on default only, local DAgger reaches 0.85–1.00
> across all six geometry variants with 0 violations, vs centralized control
> 0.55/0.40 on edge lanes (0212). Retraining the local policy at sensor ranges
> 20–100 succeeds (0.95–1.00 / 0 violations), but the range-60 policy does not
> transfer (0.00 at 20 with 1.00 violations; 0.35 at 80/100) (0213). One
> range-augmented local DAgger policy trained across masks 20–100 reaches 1.00
> success / 0 violations at every mask (0214). The separation-threshold sweep
> (0215) finds ~1.6–1.8 margin over separation 8 (teacher 1.00, local 0.85);
> threshold 10 drops to 0.85/0.65, threshold 12 to 0.20/0.00; independent
> fails all thresholds. Opt-in canonical collision (0216, radius 1) makes
> independent head-on PD collide and die (task 0.00, collisions 1.00, min sep
> 0.18) while separation-aware PD succeeds 1.00 / 0 collisions / min sep 9.94;
> default radius 0 leaves existing behavior/hashes unchanged. The 0217
> collision-radius sweep finds independent collides 1.00 for radii ≥0.5;
> teacher/local DAgger stay 1.00/0.90 through radius 8 (min sep 9.93/9.74),
> drop to 0.95/0.80 at 10, and break at 12 (0.10/0.00 success, 0.90
> collisions). A fresh-seed four-drone antipodal collision crossing (0218)
> makes independent PD collide and die 1.00 (task 0.00, min sep 0.31) while
> all-pairs separation-aware PD succeeds 1.00 / 0 collisions / min sep 7.81;
> hover and random fail. A shared 17-feature local BC/DAgger baseline (0219)
> is **mixed/negative**: local BC 0.15 success / 0.15 collisions; local DAgger
> 0.75 success / 0 collisions / min sep 5.96 vs teacher 0.95 / 9.8477, failing
> the 0.80 success and near-teacher gates (H3/H4/H7). Do not retune 0219 at
> this budget. The first drone benchmark scope is drafted as `drone-v0.1`
> (gap-waypoint, random-search, noisy-partial-report, collision-swap) under
> RFC 0051/ADR 0098 and packaged as a draft with runner/splits/expected
> summary/freeze review (ADR 0101). The initial draft on retired test seeds
> `311000–311009` failed the old learned-baseline gate H6 (noisy feedforward
> DAgger 0.70 < 0.80; validation 1.00); ADR 0102 replaces learned-baseline
> gates with task-validity/scripted/trivial reference gates and uses fresh test
> seeds `312000–312009`, reporting learned baselines as reference evidence.
> The frozen test block passes all nine task-validity gates, all four replay
> checks, and the expected-summary check (0 mismatches); `drone-v0.1` was
> **frozen on 2026-12-16** after owner approval (ADR 0103; tag `drone-v0.1`)
> and is separate from the factory ladder. A minimal read-only viewer/replay
> player (ADR 0099) and single-drone human play recorder (ADR 0100) are
> implemented. A four-drone corridor-swap audit (0220, ADR 0104) adds a
> settle-aware all-pairs teacher (independent collides 1.00/dies; teacher 1.00
> / 0 collisions / min sep 7.62), resolving parked-neighbor settling outside
> frozen `drone-v0.1`. A shared local-view BC/DAgger corridor baseline (0221,
> ADR 0105) with a robust settle-7 teacher reaches teacher parity: teacher and
> DAgger both 1.00 success / 0 collisions / min sep 6.97 (DAgger score 10.4181
> vs teacher 10.4183); local BC fails (0.00 success / 1.00 collisions). A
> geometry-shift robustness audit (0222, ADR 0106) is **mixed**: interior
> shifts and edge_lane_low stay 1.00, edge_lane_high drops to 0.85, safety
> holds everywhere (0 collisions, min sep ≥4.57), but H5 fails because mean
> edge 0.925 vs interior 1.00 misses the pre-registered degradation threshold
> (8/9 gates pass). Geometry-coverage DAgger (0223, ADR 0107) is also
> **mixed**: coverage reaches 1.00 on all six training variants and both lane
> held-outs (edge_lane_high 0.60 → 1.00, edge mean 0.80 → 1.00) with zero
> collisions and min sep ≥6.51, but falls to 0.30 on held-out compact_x vs
> control 0.90, so H6 transfer fails (9/10 gates pass). A four-drone
> formation-convoy corridor task audit (0224, ADR 0108) is **positive**:
> formation teacher 1.00 task/world success / 0 collisions / 0 formation and
> corridor violations / min sep 9.43 / peak formation radius 8.85; independent
> collides 1.00 and dies; generic separation-aware avoidance fails the formation
> task (0.00 task, 1.00 violations, world 0.25); hover/random fail; all nine
> gates pass. A shared 17-feature local-view BC/DAgger baseline (0225, ADR
> 0109) reaches teacher parity: 1.00 task/world success / 0 collisions / 0
> formation and corridor violations / min sep 9.06 / score 10.3714, while local
> BC fails (0.05 task, 0.40 collisions); a 20-feature phase-aware ablation also
> reaches 1.00 but adds no benefit (min sep 8.59 / 471.3 vs 467.3 steps), so the
> extra features are not claimed as a gain; all twelve gates pass. A geometry-
> shift robustness audit (0226, ADR 0110) is **mixed**: lane and
> formation-radius shifts stay 0.90–1.00 with zero collisions/violations, while
> travel-span shifts keep collision safety (zero collisions, min sep ≥5.60) but
> break the formation-radius constraint (wide_travel task 0.50, far_travel 0.00;
> peaks 12.53/16.16), so H6 fails (9/10 gates pass). Travel-span coverage DAgger
> (0227, ADR 0111) is **positive**: coverage reaches 1.00 task/world success / 0
> collisions / 0 violations / min sep ≥7.82 on all four training travel
> variants and three held-out travel shapes (span58, offset64, very-far); control
> travel mean 0.4833, coverage BC 0.00; all 10 gates pass. A deterministic local
> observation-noise contract (RFC 0052) and 0228 are **mixed**: clean DAgger
> succeeds at noise 0–0.02 (1.00) and 0.05 (0.80) then collapses at 0.1–0.2
> (0.05/0.00); noise-augmented 48-episode BC/DAgger partially recover max-noise
> task success (0.45/0.60 vs 0.00) but keep collisions/violations and fail
> all-level robust gates H7/H8 (8/10 gates pass). A fixed 4-frame noise-history
> filtering experiment (0229, ADR 0113, RFC 0052) is **negative/mixed**:
> 4-frame stack BC/DAgger max-noise task success 0.30/0.60 vs single-frame
> 0.60/0.70; stack formation violations 0.40–0.70; H3–H6 fail (4/8 gates). An
> actuation-delay contract/sweep (0230, ADR 0114, RFC 0053) is **mixed**:
> deterministic FIFO delay/replay exact; teacher 1.00 through delay 25, breaks
> at 30; local DAgger 1.00 through 15, 0.90/violations 0.10 at 20, fails 25–30;
> local BC fails all; H6 fails (8/9 gates). A four-drone moving-formation
> convoy task audit (0231, ADR 0115, RFC 0048) is **positive**: moving-slot
> teacher 1.00 task/world success / 0 collisions / 0 formation/corridor
> violations / min sep 9.94 / peak formation radius 9.88; independent PD
> collides 1.00; generic separation-aware avoidance 0.00 task / 1.00
> violations; hover/random fail; all nine gates pass. A shared local-view
> BC/DAgger baseline (0232, ADR 0116) is **positive with a neutral phase-aware
> ablation**: 17-feature local DAgger 1.00 task/world success / 0 collisions /
> 0 violations / min sep 9.90 / score 10.2617 matches the moving teacher; local
> BC fails (0.00 success, 0.80 collisions); a 20-feature phase-aware ablation
> also reaches 1.00 (min sep 10.00, score 10.2615) but gives no meaningful
> gain; all 12 gates pass. A geometry and target-velocity robustness audit
> (0233, ADR 0117) is **mixed/negative**: local DAgger preserves default,
> small-formation, and slow-target variants at 1.00 but degrades on lane shifts
> (low_lane 0.15/0.85 collisions, high_lane 0.70/0.30 collisions), travel
> shifts (collisions 0.85–1.00, formation violations 1.00, peaks 16.28/22.94),
> large formation (0.65/0.35 collisions), fast target (0.00/1.00 collisions),
> reverse target (timeout), and vertical target (corridor violations 1.00);
> mean BC 0.0000 vs DAgger 0.4091; teacher 1.00 and independent
> 0.00/collisions 1.00 on all variants; H5–H8 fail (7/11 gates). A geometry
> and target-velocity coverage DAgger experiment (0234, ADR 0118) is
> **positive**: coverage 1.00 on 14/15 variants and 0.95 on large_formation
> (0.05 formation violations, 0 collisions), mean coverage 0.9967 vs control
> 0.4733 vs coverage BC 0.0233, all four held-out variants 1.00, teacher 1.00
> and independent 0.00/collisions 1.00 on all; all 13 gates pass. A local
> observation-noise robustness audit (0235, ADR 0119, RFC 0052) is **mixed**:
> clean DAgger 1.00 at noise 0–0.02 and 0.10, 0.95 at 0.05, then 0.50 at 0.20;
> noisy DAgger 0.75–0.80 with 0.15 collisions/0.10 violations all levels (H6
> passes, H8 fails); noisy BC 0.40–0.70 with violations up to 0.60 (H5/H7
> fail); 7/10 gates pass. An actuation-delay sweep (0236, ADR 0120, RFC 0053)
> is **mixed**: teacher 1.00/0/0 through delay 20, 0.95 at 25, breaks at 30;
> local DAgger 0.95 at delay 0–3, 1.00 at 5, 0.95 at 8–10, 0.85 at 12,
> 0.75/0.20 collisions at 15, 0.65/0.30 formation violations at 20 (peak
> 11.69), fails 25–30; local BC 0.00/0.05; H6 fails (8/9 gates). A
> delay-augmented DAgger experiment (0237, ADR 0121, RFC 0053) is **positive**:
> delayed DAgger 1.00 task/world / 0 collisions / 0 violations at every delay
> 0–20 including held-out {1,3,5,10,15}; robust mean 1.00 vs control 0.905 vs
> delayed BC 0.46; high-delay mean 1.00 vs control 0.80; fails 25–30; all 12
> gates pass. A moving-formation wind robustness/wind-augmented DAgger
> experiment (0238, ADR 0122) is **mixed**: wind-augmented DAgger reaches 1.00
> task/world / 0 collisions / 0 violations on all nine variants including
> held-out y/diagonal winds; control all mean 0.7444 / nonzero 0.7250; wind BC
> 0.0222; H3 default control (0.90/0.10 collisions) and H9 nonzero improvement
> (+0.275 < +0.30) fail, 10/12 gates pass. A velocity-aware local observation
> extrapolation experiment (0239, ADR 0123) is **negative for the feature
> gain**: 17-feature local and 19-feature velocity-aware DAgger both mean 0.6125
> on unseen velocities (H7/H8 fail, 8/10 gates). An extrapolation-velocity
> coverage DAgger experiment (0240, ADR 0124) is **positive**: 15-variant
> coverage reaches 1.00 task/world / 0 collisions / 0 violations on all nine
> evaluated variants including four fresh held-out velocities, vs control
> extrapolation mean 0.6625 and coverage BC 0.0333; all 12 gates pass. A
> noise-augmented extrapolation-velocity coverage DAgger experiment (0241,
> ADR 0125) is **mixed**: 8/11 gates pass (H5/H7/H8 fail); high-noise mean
> success rises 0.00 → 0.88 and default/fast stay 1.00 across noise 0–0.2,
> but vertical/reverse/slow held-out variants retain formation violations/
> collisions and zero-noise mean regresses to 0.84 vs control 0.99; noisy BC
> 0.12. An action-conditioned control-dynamics prediction task audit (0242,
> ADR 0126) is **positive** (7/7 gates) but linear-saturated: 42 state + 40
> action features predict 42 state features 5 ticks ahead; linear test MSE
> 0.000164 vs copy 0.000896 and cosine 0.999780 vs 0.998745, action
> sensitivity 0.009892; MLP weaker (MSE 0.0327); shift linear MAE/cosine beat
> copy but MSE tied/slightly worse. An offline recovery-flight-log control
> experiment (0243, ADR 0127) is **positive**: clean teacher labels on
> perturbed trajectories (30 episodes cycling action perturbations
> {0,0.5,1.0,1.5}, 63,736 rows, zero online student queries) reach 1.00
> task/world / 0 collisions / 0 violations / min sep 9.45 / score 10.2619
> vs teacher 10.2618, while clean-log BC is 0.00 and row-matched clean BC
> 0.35; all 10 gates pass. An offline recovery-flight-log velocity coverage
> experiment (0244, ADR 0128) is **mixed**: 8/10 gates pass (H5/H6 fail);
> recovery-log BC lifts 9-variant mean success from clean 0.0222 / matched
> 0.0000 to 0.5333 (extrap 0.6000, held-out 0.3625) and default to 0.95,
> but hard held-out variants remain unsafe with collisions/formation/corridor
> failures (fast 0.15/0.85 collisions, vertical 0.45/0.25 formation+0.50
> corridor, reverse 0.05/0.20 collisions/0.50 formation). A 2×-budget offline
> recovery velocity coverage experiment (0245, ADR 0129) is **mixed**: 8/10
> gates pass (H5/H6 fail); recovery mean rises to 0.9000 (clean 0.0111,
> matched 0.0000; extrap 0.8875, held-out 0.8875), six variants reach 1.00,
> held-out vertical is 0.95 with 0.05 corridor, and reverse variants remain
> 0.55/0.60 with collisions/formation/timeouts. A reverse-weighted recovery
> coverage experiment (0246, ADR 0130) is **negative/mixed**: 8/10 gates
> (H5/H6 fail); weighting reverse variants 3× drops mean success to 0.6111
> (below uniform 0.9000), fast/vertical 0.60, reverse 0.10/0.00 with
> collisions/formation failures, clean/matched 0.0000. Combined geometry and
> sensor-range coverage for crossing-swap (0247, ADR 0131) is **positive**:
> 10/10 gates; one local policy across 6 geometries × 5 ranges reaches mean
> 0.9833 over the 6×3 grid (all combos ≥0.95, zero violations, min sep
> ≥8.64; range-mismatch 0.9875) vs control 0.3583 (range-mismatch 0.0542)
> and BC 0.2306, closing item 55. Event-focused nonlinear dynamics (0248,
> ADR 0132) is **mixed**: 9/11 gates pass (H7/H8 fail); event-rich 12×12
> test event hybrid MSE 0.009772 vs linear 0.151789 / copy 0.246273 (event
> 0.020339 vs 0.241844; non-event 0.000237 vs copy 0.001569); shift-wind
> overall 0.038182 beats copy/linear but event ratio 0.314× misses 0.25×;
> shift-speed 0.107962 beats copy but loses to linear 0.091665 and non-event
> degrades to 0.087028. The second drone benchmark `drone-v0.2` (RFC
> 0054/ADR 0133/0134; corridor-swap, formation-convoy, moving-formation) is
> frozen 2026-12-25 (tag `drone-v0.2`) after passing 9/9 reference gates and
> exact replays on formal fresh seeds 328000–328009. There is no learned assignment.
> Noise-history/recurrent filtering, structured/alternative offline
> recovery algorithms, clean/noise curricula, model-based control,
> probability-calibrated policies, assignment, or turning-point sweeps are
> next before a benchmark. A proper actor-critic at a much larger
> budget remains a separate decision.
> End-to-end learned multi-agent control under partial views remains the open
> method axis.

## Summary

The causal line produced six frozen standard tasks (`factory-v0.12`–`v0.18`) and
is now saturated at the current content. The multi-agent and deep-RL follow-ups
are negative or mixed, and generative coverage is still blocked by a content
grammar that is too small. The next step should be a **new world/content
mechanic**, not another causal variant or another budget tune.

## What was added

| Experiment | Benchmark | Result |
|---|---|---|
| 0107 dynamic order arrivals | `factory-v0.12` | standard; Q 271.1/0.70, oracle 316.2/0.90 |
| 0108 root-cause diagnosis | `factory-v0.13` | standard; graph MLP 0.6625 top-1 |
| 0109 edge recovery | `factory-v0.14` | standard; logistic AUROC 0.914 / AP 0.835 |
| 0110 active intervention | `factory-v0.15` | standard; active-low AUROC 0.834 / AP 0.776 |
| 0111 latent-confounder robustness | `factory-v0.16` | standard; GBDT 0.800 / 0.681 |
| 0112 latent-edge recovery | `factory-v0.17` | standard; combined GBDT 0.975 / 0.911 |
| 0113 latent-cluster recovery | `factory-v0.18` | standard; combined MLP ARI 0.852 |

The causal ladder is internally consistent:

- known graph, root-cause diagnosis (0108);
- observed-edge recovery under sampled interventions (0109);
- active selection of interventions (0110);
- confounder-robust observed edges (0111);
- pair-level latent edges (0112);
- cluster-level latent groups (0113).

Each adds a distinct label or assumption. None recovers hidden node identities
or a full latent graph; 0113 is the practical limit of the current graph model.

## Negative and mixed follow-ups

| Experiment | Result | Decision |
|---|---|---|
| 0114 joint-action BC on sequential crews | 0.0/0.04 vs assigned 33.6/1.00 | negative; joint-BC line closed |
| 0115 PPO on order control at 100k | 247.3/1.00 vs random 243.2, BC 257.2 | negative; PPO closed at 100k |
| 0141 PPO on order control at 300k | 259.45/1.00 vs random 243.2, BC 257.2, Q 259.5 | positive but shallow; all gates pass; no freeze |
| 0116 rollout-ranked two-crew assignment | 260.0/1.00 vs nearest 255.5, oracle 260.0 | positive but shallow; no freeze |
| 0117 twin-line rollout ranker | 448.0/0.60 vs greedy 427.0, oracle 448.0/0.60 | mixed; success gate unattainable; no freeze |
| 0142 assignment BC with scripted control | 28.8/0.68 vs BC 9.2/0.20, assigned 33.6/1.00 | positive hybrid but partial; end-to-end remains open |
| 0143 terrain-aware end-to-end | 27.2/0.68 vs frozen 14.8/0.28, assigned 33.6/1.00 | positive diagnostic but partial; no freeze |
| 0144 learned acquisition | 0.800 AUROC vs random 0.772, active-low 0.834 | negative; learned-acquisition line closed |
| 0145 value-of-information acquisition | 0.8331 AUROC vs active-low 0.8336, random 0.7718 | negative near-tie; VOI line closed |
| 0146 sixteen-node active intervention | 0.8161 AUROC vs random 0.7788, oracle 0.8392 | positive scale diagnostic; no freeze |
| 0147 VOI at 16 nodes | 0.8081 AUROC vs random 0.7788, active-low 0.8161 | negative; learned-acquisition scale line closed |
| 0148 shared-kit 3-crew pilot | greedy 326 vs oracle 326; radius-10 greedy 250 vs oracle 254 | control; not promoted |
| 0149 sequential shared repair bay | assigned 84.4/1.00; slot gap 42.4 | positive task audit; no learned baseline |
| 0150 factored BC on shared bay | 23.6/0.36 vs single 26.8/0.28, assigned 84.4/1.00 | negative; factored-BC line closed |
| 0151 assignment hybrid on shared bay | 46.0/0.88 vs single 26.8/0.28, factored 23.6/0.36 | positive hybrid; movement scripted |
| 0152 factored-Q pilot | 0.0/0.00 vs assigned 84.4/1.00 | pilot negative; not promoted |
| 0153 centralized assignment critic | 37.6/0.84 vs hybrid 46.0/0.88 | mixed; H4/H5 fail |
| 0154 per-step slot critic | 75.6/1.00 vs assigned 84.4/1.00, hybrid 46.0/0.88 | positive hybrid; movement scripted |
| 0155 combined assignment + slot pilot | 64.8/0.68 vs slot critic 75.6/1.00 | pilot negative; not promoted |
| 0156 co-trained slot critic pilot | 62.4/0.80 vs slot critic 75.6/1.00 | pilot negative; not promoted |
| shared-bay scope review | criteria: learned hybrid, Phase 2, expected summary | no Phase 1 freeze (0063) |
| 0157 learned movement | 80.8/1.00 vs assigned 84.4/1.00, slot critic 75.6/1.00 | positive hybrid; no freeze |
| 0158 40-seed stability | assigned 90.9/1.00, movement 88.7/1.00, slot gap 25.15 | stable; no freeze |
| 0159 local-view shared bay | local assigned 69.6/0.80 vs full oracle 84.4/1.00, gap 14.8 | positive Phase 2a; no learned local policy |
| 0160 learned local movement | 69.6/0.80 vs local assigned 69.6/0.80, full oracle 84.4/1.00 | positive baseline; parity |
| 0161 learned local assignment | 30.8/0.48 vs local assigned 69.6/0.80, local greedy 53.6/0.68 | negative; line closed |
| 0162 report memory pilot | local assigned 69.6/0.80 across ages 50–200 | control; not promoted |
| 0163 per-crew report channel | report greedy 53.6/0.68 vs union 69.6/0.80, full 84.4/1.00 | positive audit; no learned reporter |
| 0164 centralized joint reporter | 20.8/0.20 vs report greedy 53.6/0.68 | negative; learned-reporter line closed |
| shared-bay closeout | Phase 1/2a/2c diagnostics; best learned hybrid | line closed (0066); no freeze |

The multi-agent picture is:

- centralized one-shot assignment is easy for scripted rules and the rollout
  ranker;
- sequential joint control is hard for BC;
- the twin-line layout is score-learnable but not success-solvable on the
  9000–9009 block;
- learned assignment is the first positive learned coordination layer (0142),
  but it relies on scripted movement and still trails the scripted assignment;
- a local terrain view enables learned movement (0143: 0.68 success vs 0.28
  without terrain) but is still below scripted control;
- learned acquisition does not beat active-low (0144: 0.800 vs 0.834); the
  upstream-first heuristic remains the causal active-design standard;
- value-of-information acquisition ties active-low but does not beat it (0145:
  0.8331 vs 0.8336); the upstream-first heuristic remains the standard;
- active-low still helps at 16 nodes with a 12-node budget (0146: +0.037
  AUROC), but the gain shrinks with scale;
- VOI is negative at 16 nodes (0147: 0.8081 vs active-low 0.8161); learned
  acquisition is closed at both scales;
- a one-shot 3-crew shared-kit task is a control (0148 pilot); shared resources
  need a sequential task and a new RFC;
- the sequential shared repair bay is valid (0149) but still needs a learned
  baseline; `factory-v0.6` remains the frozen challenge;
- factored per-crew BC is negative on the shared bay (0150); a CTDE/graph
  policy is the next learned-baseline pre-registration;
- assignment is learnable on the shared bay (0151: 46.0/0.88), but the hybrid
  still scripts movement and trails the assigned ceiling;
- a naive factored-Q pilot collapses (0152); a proper centralized-critic
  actor-critic or graph policy is needed;
- a centralized assignment critic is mixed (0153); the pairwise hybrid remains
  the best learned baseline, and a per-step critic/actor-critic is needed;
- a per-step slot critic is positive (0154: 75.6/1.00), but assignment and
  movement are still scripted;
- a naive combination of the assignment and slot heads is negative (0155); a
  joint/co-trained actor-critic is needed;
- co-training the slot critic on hybrid states is also negative (0156); the
  combined-head line is closed;
- the shared-bay scope review recommends no Phase 1 freeze (0063); the task
  remains diagnostic until a joint actor-critic/learned movement or Phase 2;
- learned movement is positive (0157: 80.8/1.00) but still hybrid; a fully
  end-to-end policy or Phase 2 remains open;
- the 40-seed block is stable (0158), strengthening the freeze case but not
  satisfying the end-to-end/Phase 2/expected-summary criteria;
- Phase 2a local views are valid (0159), but no learned local policy or report
  channel exists yet;
- learned local movement is at parity (0160); a learned local assignment or
  report channel is still open;
- learned local assignment is negative (0161); a graph/uncertainty-aware model
  or report channel is still open;
- shared report memory is a control (0162); real communication needs per-crew
  observations, not a union;
- the Phase 2c per-crew report channel is valid (0163); a learned reporter is
  the next communication method;
- the learned joint reporter is negative (0164); a different communication
  objective is needed;
- the shared-bay method line is closed as diagnostic (0066); no further head
  variants on the recorded budgets;
- no result justifies a general multi-agent claim.

## Generative status

The 0087 audit found 7 unique line sequences. A quick enumeration with a richer
task-layer grammar (one miner, one furnace, optional assembler, belts, depot;
length 5–9) gives **25** unique sequences. That is better than 7 but still too
small for a meaningful generative benchmark; a model would mostly memorize the
grammar. Generative coverage remains **blocked by content**, not by model
choice.

## Saturation and gaps

**Saturated / closed:**

- linear and nonlinear transition planning;
- local-policy multi-agent control and tabular CTDE;
- joint-action sequential-crew BC;
- PPO through 100k (300k is positive but shallow, 0141);
- retention/view gating and the guarded adaptation cost line;
- causal variants on the current 10-node graph.

**Open but large:**

- end-to-end learned multi-agent control under partial views, larger local views, or agent failure;
- generative layout/recipe grammar with enough unique content;
- root-cause/full latent graph with hidden node identities;
- deep RL with a different objective (not another budget extension);
- a learned acquisition policy at the 16-node scale, a different objective, or
  latent-node active design.

## Recommendation

The next scope should be a **new content mechanic**, not another task on the
current 10-node causal graph or another multi-agent budget tune.

Leading options:

1. **Splitter/merger or byproduct content grammar.** Adds real spatial/recipe
   structure and creates enough unique sequences for a generative task.
2. **Dynamic demand shocks / cancellations** on the order line. Adds a new
   demand axis, but risks saturating like order control.
3. **Harder multi-agent layout with partial views/agent failure.** High cost;
   previous visibility/communication results are negative on the current
   layouts.

Recommendation: **splitter/merger content grammar** first. It serves both the
spatial and generative gaps, and it can be scoped as an opt-in mechanic without
changing the frozen ladder.

## Do not

- Add another causal variant on the same 10-node graph.
- Tune 0114/0115/0116/0117.
- Lower the multi-agent success gate.
- Call the shallow ranker a general multi-agent solution.
- Freeze a generative task on 25 sequences.

## Next

1. Owner decision: approve a new content mechanic (splitter/merger or
   byproduct grammar) or a harder multi-agent layout.
2. Write an RFC and ADR before implementation.
3. Keep `factory-v0.7`–`factory-v0.18` frozen.
4. Re-run the full check and export after the scope decision.
