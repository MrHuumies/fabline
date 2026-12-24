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
| Causal / counterfactual | strong | task-level removal, root-cause diagnosis, edge recovery, active intervention (frozen `factory-v0.15`; learned acquisition negative 0144; VOI near-tie 0145; 16-node scale positive 0146; learned VOI negative 0147), confounder robustness, pair-level latent edges, latent clusters, hidden-node identity (frozen `factory-v0.19`), overlapping children (challenge 0136–0139, line closed); full latent graph (challenge 0140, line closed) |
| Self-supervised | strong | next-state, masked-grid, control-dynamics |
| Robustness / OOD | partial | path shift, stochastic power, dynamic demand; no adversarial shift |
| Uncertainty / calibration | partial | power/fault calibration; POMDP challenge |
| Efficiency | partial | cost experiments; not a public benchmark |
| Multi-agent | partial | sequential-crew challenge; local views/report negative; joint-action BC negative (0114); shallow ranker positive (0116); twin-line ranker mixed (0117); assignment hybrid positive but partial (0142); terrain end-to-end partial (0143); shared bay baseline positive (0149); factored BC negative (0150); assignment hybrid positive (0151); factored-Q pilot collapsed (0152); centralized critic mixed (0153); slot critic positive (0154); combined/co-trained pilots negative (0155/0156); learned movement positive (0157); 40-seed stable (0158); local view valid (0159); local movement parity (0160); local assignment negative (0161); report memory control (0162); report channel valid (0163); learned reporter negative (0164); line closed diagnostic (0066); one-shot shared-kit control (0148 pilot) |
| Generative | partial | grammar feasible (0118); token n-gram/GRU negative (0119/0121); action policies positive but non-discriminating (0120/0122); functional audit below oracle (0123); action-only neural mixed (0124); structural positive (0125); graph/tree positive (0126); world junction audit splitter-positive/merger-mixed (0127); fixed-downstream ceiling positive (0128); macro ranker negative (0129); backpressure positive (0130); control env positive (0131); search negative (0132); order-aware positive but modest (0133); line closed |

## World #2 — 2D drones (MVP + first tasks)

A parallel world for continuous physics, partial views, multi-agent
coordination, robustness, calibration, offline data, and efficiency. The
deterministic core, replay record, read-only render state, global waypoint task
(0165), BC/DAgger baseline (0166), local range/obstacle scaffold (0167),
blocked-waypoint task (0168), blocked-waypoint BC/DAgger (0169), offset-gap task
(0170), limited-data gap BC/DAgger (0171), target-search task (0172), randomized-
target search (0173), randomized-target BC/DAgger (0174), frame-stack search
BC/DAgger (0175), GRU search BC/DAgger (0176), wind robustness (0177),
multi-wind generalization (0178), multi-direction wind training (0179), a true
online GRU negative (0180), two-target search (0181), joint two-target BC/DAgger
(0182), scout/follower report (0183), report receiver BC/DAgger (0184),
partial-coordinate report (0185), its learned receiver (0186), the noisy
partial-coordinate report (0187), the negative feed-forward learned noisy
receiver (0188), the positive fixed-window GRU noisy receiver (0189), the
moving-target delayed report (0190), its saturated learned receiver (0191), the
flat delay sweep (0192), the fast delay-sensitive regime (0193), the mixed
learned long-delay receiver (0194), the bouncing-target delayed report (0195),
its saturated learned receiver (0196), the bouncing speed sweep (0197), the
negative cross-speed learned receiver (0198), the mixed multi-speed learned
receiver (0199), the positive dense-speed learned receiver (0200), the bouncing
delay × speed grid (0201), the cost-aware report-precision task + learned
reporter (0202), the noisy partial-observation report-precision task +
cost-aware learned reporter (0203), the geometry-leak audit + leak-free noise
sweep (0204), the leak-free threshold sweep + validation-calibration audit
(0205), the validation-size + full-cutoff calibration audit (0206), the
task-layer crossing-swap separation task (0207), its learned separation
BC/DAgger baseline (0208), geometry-shift robustness (0209),
geometry-coverage DAgger recovery (0210), the factored local-observation
separation policy (0211), its geometry-shift robustness audit (0212), the
local sensor-range sweep/transfer audit (0213), range-augmented local DAgger
training (0214), the separation-threshold safety-margin sweep (0215), the
opt-in canonical collision-swap task (0216), the collision-radius
safety-margin sweep (0217), the four-drone canonical collision crossing task
(0218), the mixed/negative shared local BC/DAgger baseline (0219), the
settle-aware four-drone corridor-swap canonical collision task (0220), the
shared local BC/DAgger corridor baseline with robust settle-7 teacher (0221),
its mixed geometry-shift robustness audit (0222), its mixed geometry-coverage
DAgger audit (0223), the formation-convoy corridor task (0224), the shared
local-view formation-convoy BC/DAgger baseline (0225), its mixed geometry
robustness audit (0226), its positive travel-span coverage DAgger (0227),
its mixed local observation-noise robustness (0228), its negative/mixed
fixed-window noise-history filtering (0229), its mixed actuation-delay
contract/sweep (0230), the moving-formation convoy task (0231), the
shared local-view moving-formation BC/DAgger baseline (0232), its
mixed/negative geometry/target-velocity robustness audit (0233), its
positive geometry/target-velocity coverage DAgger (0234), its mixed local
observation-noise robustness audit (0235), its mixed moving-formation
actuation-delay sweep (0236), its positive delay-augmented DAgger (0237), its
mixed moving-formation wind robustness/wind-augmented DAgger (0238), its
negative velocity-aware observation extrapolation (0239), its positive
extrapolation-velocity coverage DAgger (0240), its mixed noise-augmented
extrapolation-velocity coverage DAgger (0241), and its positive
action-conditioned control-dynamics prediction task audit (0242), and its
positive offline recovery-flight-log control (0243), and its mixed offline
recovery-flight-log velocity coverage (0244), and its mixed 2×-budget offline
recovery-flight-log velocity coverage (0245), and its negative/mixed
reverse-weighted offline recovery velocity coverage (0246), and its positive
combined geometry and sensor-range coverage DAgger for crossing-swap (0247),
and its mixed event-focused nonlinear control-dynamics prediction task audit
(0248) are implemented, and the approved second drone benchmark scope/draft
package `drone-v0.2` (RFC 0054/ADR 0133; three four-drone fixed-geometry tasks;
formal fresh draft block passes 9/9 reference gates; not frozen, no tag) is
packaged. The first-benchmark scope `drone-v0.1` selects four tasks
(gap-waypoint, random-search, noisy-partial-report, collision-swap) under
RFC 0051/ADR 0098 and is packaged as a draft with runner/splits/expected
summary/freeze review (ADR 0101). The initial draft run on retired test seeds
`311000–311009` failed the old learned-baseline gate H6 (noisy feedforward
DAgger 0.70 < 0.80; validation 1.00); ADR 0102 replaces learned-baseline gates
with task-validity/scripted/trivial reference gates and pins fresh test seeds
`312000–312009`, reporting learned baselines as reference evidence. The
frozen test block passes all nine task-validity gates, all four replay checks,
and the expected-summary check (0 mismatches); `drone-v0.1` was **frozen on
2026-12-16** after owner approval (ADR 0103; tag `drone-v0.1`) and is separate
from the factory ladder. A minimal read-only viewer/`DroneReplay` playback
player (`drone-render`, ADR 0099) and single-drone human play recorder
(`drone-play`, ADR 0100) are implemented. The 0220 corridor-swap audit adds a
settle-aware all-pairs teacher (independent collides 1.00; teacher 1.00/0
collisions/min sep 7.62), 0221 adds a robust settle-7 local BC/DAgger
baseline (DAgger 1.00 success/0 collisions/min sep 6.97, score 10.4181 vs
teacher 10.4183; BC fails 0.00/1.00 collisions), and 0222 geometry robustness
is mixed (interior/edge_lane_low 1.00, edge_lane_high 0.85, zero collisions/min
sep ≥4.57 all variants; H5 boundary-degradation gate fails, 8/9 gates pass),
and 0223 geometry-coverage DAgger is mixed (1.00 on six training variants +
two lane held-outs, edge_high 0.60 → 1.00, zero collisions/min sep ≥6.51, but
heldout_compact_x 0.30 vs control 0.90, H6 transfer fails, 9/10 gates pass),
and 0224 formation-convoy corridor task audit is positive (formation teacher
1.00/0 collisions/0 formation+corridor violations/min sep 9.43/peak formation
radius 8.85; independent collides 1.00; generic avoidance task 0.00/violations
1.00; hover/random fail; 9/9 gates; no learned baseline), 0225 shared
local-view formation-convoy DAgger is positive (17-feature local DAgger 1.00
task/world/0 collisions/0 violations/min sep 9.06/score 10.3714 matches
teacher; local BC fails 0.05/0.40 collisions; phase-aware 20-feature ablation
also 1.00 but no benefit, min sep 8.59; 12/12 gates), and 0226 formation
geometry robustness is mixed (lane/formation-radius shifts 0.90–1.00/0
collisions/0 violations; travel shifts keep zero collisions/min sep ≥5.60 but
break formation constraint: wide_travel task 0.50, far_travel 0.00, peaks
12.53/16.16; H6 fails, 9/10 gates), and 0227 travel-span coverage DAgger is
positive (1.00 task/world / 0 collisions / 0 violations / min sep ≥7.82 on
four training travel variants + three held-out travel shapes; control travel
mean 0.4833; coverage BC 0.00; 10/10 gates), and 0228 local observation-noise
robustness is mixed (clean DAgger 1.00 at noise 0–0.02, 0.80 at 0.05, 0.05 at
0.1, 0.00 at 0.2; noisy 48-episode BC/DAgger max-noise task 0.45/0.60 vs clean
0.00 but H7/H8 all-level robust gates fail due collisions/violations, 8/10
gates; RFC 0052 deterministic noise contract), and 0229 fixed-window
noise-history filtering is negative/mixed (4-frame stack BC/DAgger max-noise
task 0.30/0.60 vs single-frame 0.60/0.70; stack formation violations 0.40–0.70;
H3–H6 fail, 4/8 gates), and 0230 actuation-delay contract/sweep is mixed (RFC
0053 deterministic queue/replay exact; teacher 1.00 through delay 25, breaks at
30; local DAgger 1.00 through 15, 0.90/violations 0.10 at 20, fails 25–30;
local BC fails all; H6 fails, 8/9 gates), and 0231 moving-formation convoy task
audit is positive (moving teacher 1.00 task/world / 0 collisions / 0
formation+corridor violations / min sep 9.94 / peak 9.88; independent collides
1.00; generic avoidance 0.00 task / 1.00 violations; hover/random fail; 9/9
gates; no learned baseline), and 0232 shared local-view moving-formation
BC/DAgger is positive with a neutral phase-aware feature ablation (17-feature
local DAgger 1.00 task/world / 0 collisions / 0 violations / min sep 9.90 /
score 10.2617 matches teacher; local BC fails 0.00 / 0.80 collisions;
20-feature phase-aware ablation also 1.00, min sep 10.00 / score 10.2615, no
meaningful gain; 12/12 gates), and 0233 geometry/target-velocity robustness is
mixed/negative (default/small-formation/slow-target 1.00; lane shifts
0.15/0.85 collisions and 0.70/0.30 collisions; travel collisions 0.85–1.00 and
formation violations 1.00, peaks 16.28/22.94; large formation 0.65/0.35
collisions/0.15 formation violations; fast target 0.00/1.00 collisions/0.40
formation violations; reverse timeout; vertical corridor violations 1.00; mean
local BC 0.0000 vs local DAgger 0.4091; teacher 1.00 all; independent
0.00/collisions 1.00 all; H5–H8 fail, 7/11 gates), and 0234 moving-formation
geometry/target-velocity coverage DAgger is positive (coverage 1.00 on 14/15
variants and 0.95 on large_formation with 0.05 formation violations / 0
collisions; mean coverage 0.9967 vs control 0.4733 vs coverage BC 0.0233; four
held-out variants all 1.00; eight 0233-failing variants 0.99375 vs control
0.21875; teacher 1.00 all; independent 0.00/collisions 1.00 all; 13/13 gates),
and 0235 moving-formation local observation-noise robustness is mixed (clean
DAgger 1.00 at noise 0–0.02/0.10, 0.95 at 0.05, 0.50 at 0.20; noisy DAgger
0.75–0.80 with 0.15 collisions/0.10 violations all levels; noisy BC 0.40–0.70
with violations up to 0.60; teacher 1.00/0 collisions/0 violations; H5/H7/H8
fail, 7/10 gates), and 0236 moving-formation actuation-delay sweep is mixed
(teacher 1.00/0/0 through delay 20, 0.95 at 25, breaks at 30; local DAgger 0.95
at delay 0–3, 1.00 at 5, 0.95 at 8–10, 0.85 at 12, 0.75/0.20 collisions at 15,
0.65/0.30 formation violations at 20, fails 25–30; local BC 0.00/0.05; H6
fails, 8/9 gates), and 0237 delay-augmented DAgger is positive (1.00 task/world
/ 0 collisions / 0 violations at every delay 0–20 including held-out
{1,3,5,10,15}; robust mean 1.00 vs control 0.905 vs delayed BC 0.46;
high-delay mean 1.00 vs control 0.80; fails 25–30; 12/12 gates), and 0238
moving-formation wind robustness/wind-augmented DAgger is mixed (wind DAgger
1.00 task/world / 0 collisions / 0 violations on all nine variants including
held-out y/diagonal winds; control all mean 0.7444 / nonzero 0.7250; wind BC
0.0222; H3 default control (0.90/0.10 collisions) and H9 nonzero improvement
(+0.275 < +0.30) fail, 10/12 gates), 0239 velocity-aware observation
extrapolation is negative (17-feature local and 19-feature velocity-aware
DAgger both mean 0.6125; fast 0.60 vs 0.35, vertical 0.85 vs 1.00, reverse 0.00
vs 0.10; H7/H8 fail, 8/10 gates), and 0240 extrapolation-velocity coverage
DAgger is positive (1.00 task/world / 0 collisions / 0 violations on all nine
evaluated variants incl four held-out velocities; control extrap mean 0.6625
vs coverage 1.0000, coverage BC 0.0333; all 12 gates), 0241
noise-augmented extrapolation-velocity coverage is mixed (8/11 gates;
H5/H7/H8 fail; high-noise mean 0.00 → 0.88 and default/fast 1.00 across
noise 0–0.2, but vertical/reverse/slow retain formation violations/
collisions and zero-noise mean regresses to 0.84 vs control 0.99; noisy BC
0.12), and 0242 action-conditioned control-dynamics prediction is a positive
task audit but linear-saturated (7/7 gates; linear test MSE 0.000164 vs
copy 0.000896, cosine 0.999780 vs 0.998745, action sensitivity 0.009892;
MLP weaker; shift linear MAE/cosine beat copy but MSE tied/slightly worse),
and 0243 offline recovery-flight-log control is positive (10/10 gates;
clean teacher labels on trajectories perturbed at levels {0,0.5,1.0,1.5}
reach 1.00 task/world / 0 collisions / 0 violations / min sep 9.45 /
score 10.2619 vs teacher 10.2618 with zero online student queries, while
clean log BC is 0.00 and row-matched clean BC 0.35), and 0244 offline
recovery-flight-log velocity coverage is mixed (8/10 gates; H5/H6 fail;
recovery mean 0.5333 vs clean 0.0222/matched 0.0000, default 0.95, but
hard held-out variants remain unsafe with collisions/formation/corridor
failures), and 0245 2×-budget offline recovery-flight-log velocity
coverage is mixed (8/10 gates; H5/H6 fail; mean 0.9000 vs clean
0.0111/matched 0.0000, six variants 1.00, heldout vertical 0.95/0.05
corridor, reverse 0.55/0.60 with collisions/formation/timeouts), and 0246
reverse-weighted offline recovery coverage is negative/mixed (8/10 gates;
H5/H6 fail; mean 0.6111 below uniform 0.9000, fast/vertical 0.60, reverse
0.10/0.00 with collisions/formation failures, clean/matched 0.0000), all
outside frozen `drone-v0.1`. Combined geometry and sensor-range coverage for
crossing-swap (0247) is positive (10/10 gates; mean 0.9833 over 6×3 grid,
all combos ≥0.95 / 0 violations / min sep ≥8.64, range-mismatch 0.9875 vs
control 0.3583/0.0542 and augmented BC 0.2306; closes item 55). Event-focused
nonlinear dynamics (0248) is mixed (9/11 gates; H7/H8 fail): event-rich 12×12
test event hybrid MSE 0.009772 vs linear 0.151789 / copy 0.246273, event
0.020339 vs 0.241844, non-event 0.000237 vs copy 0.001569; shift-wind overall
0.038182 beats copy/linear but event ratio 0.314× misses 0.25×; shift-speed
0.107962 beats copy but loses to linear 0.091665 and non-event 0.087028. The
draft `drone-v0.2` package (RFC 0054/ADR 0133; not frozen) adds corridor-swap,
formation-convoy, and moving-formation on fresh seeds 328000–328009, with all
nine reference gates and exact replays passing in the formal draft block
(teacher/local DAgger 1.00; weak local BC references). See
[`worlds/drone.md`](worlds/drone.md), the
[user-facing HTML overview](worlds/drone.html),
RFC 0046/0047/0048/0049/0050/0051/0052/0053/0054, ADR 0067–0133.

| Axis | Target |
|---|---|
| Continuous control | waypoint task (0165); BC/DAgger positive (0166); blocked local BC saturates (0169) |
| Temporal / world models | frame-stack search BC (0175): 4-frame BC 0.50, DAgger 1.00; 12-step GRU (0176): BC 0.70, DAgger 1.00; true online GRU negative at matched budget (0180); actuation-delay contract/sweep (0230, RFC 0053): teacher 1.00 through delay25, breaks at30; local DAgger 1.00 through15, 0.90/violations0.10 at20, fails25–30; H6 fails (8/9 gates); moving-target formation convoy task (0231, RFC 0048): moving teacher 1.00/0 collisions/0 violations/min sep9.94/peak9.88, independent collides1.00, generic avoidance0.00/1.00 violations, all9 gates; moving-formation local BC/DAgger (0232): 17-feature local DAgger 1.00 task/world/0 collisions/0 violations/min sep9.90/score10.2617 matches teacher, local BC fails0.00/0.80 collisions; phase-aware ablation also1.00/min sep10.00/score10.2615/no meaningful gain, all12 gates; moving-formation robustness/mixed: default/small-form/slow 1.00, lane 0.15/0.85+0.70/0.30 collisions, travel 0.85–1.00 collisions+1.00 violations, large 0.65/0.35 collisions, fast 0.00/1.00 collisions, reverse timeout, vertical corridor1.00; mean BC0.00 vs DAgger0.4091; H5–H8 fail, 7/11 gates (0233); moving-formation coverage DAgger positive: 1.00 on 14/15 variants + 0.95 large_formation (0.05 formation violations, 0 collisions), mean 0.9967 vs control 0.4733 vs BC 0.0233, four held-out variants 1.00, teacher 1.00 all, independent 0.00/collisions 1.00 all, 13/13 gates (0234); moving-formation observation-noise robustness mixed: clean DAgger 1.00 at noise 0–0.02/0.10, 0.95 at 0.05, 0.50 at 0.20; noisy DAgger 0.75–0.80 with 0.15 collisions/0.10 violations all levels; noisy BC 0.40–0.70 with violations up to 0.60; H5/H7/H8 fail, 7/10 gates (RFC 0052, 0235); moving-formation actuation-delay sweep mixed: teacher 1.00/0/0 through delay 20, 0.95 at 25, breaks at 30; local DAgger 0.95 at 0–3, 1.00 at 5, 0.95 at 8–10, 0.85 at 12, 0.75/0.20 collisions at 15, 0.65/0.30 formation violations at 20 (peak 11.69), fails 25–30; local BC 0.00/0.05; H6 fails, 8/9 gates (RFC 0053, 0236); delay-augmented DAgger positive: 1.00 task/world / 0 collisions / 0 violations at every delay 0–20 including held-out {1,3,5,10,15}, robust mean 1.00 vs control 0.905 vs delayed BC 0.46, high-delay mean 1.00 vs control 0.80, fails 25–30, 12/12 gates (RFC 0053, 0237); moving-formation wind robustness mixed: wind DAgger 1.00 task/world / 0 collisions / 0 violations on all nine variants (five x-axis training + four held-out y/diagonal winds), control all mean 0.7444 / nonzero 0.7250, wind BC 0.0222; H3 default control (0.90/0.10 collisions) and H9 nonzero improvement (+0.275 < +0.30) fail, 10/12 gates (0238); velocity-aware observation extrapolation negative: 17-feature local and 19-feature velocity-aware DAgger both mean 0.6125 on unseen velocities (fast 0.60 vs 0.35, vertical 0.85 vs 1.00, reverse 0.00 vs 0.10); H7/H8 fail, 8/10 gates (0239); extrapolation-velocity coverage DAgger positive: 15-variant coverage (11 base + four extrapolation velocities) 1.00 task/world / 0 collisions / 0 formation+corridor violations on all 9 evaluated variants incl four held-out velocities (min sep ≥6.94, peak ≤10.57), coverage extrap mean 1.00 vs control 0.6625 vs BC 0.0333, all 12 gates (0240); noise-augmented extrapolation-velocity coverage mixed: 8/11 gates (H5/H7/H8 fail), high-noise mean 0.00 → 0.88 and default/fast 1.00 across noise 0–0.2, but vertical/reverse/slow retain formation violations/collisions and zero-noise mean regresses to 0.84 vs control 0.99; noisy BC 0.12 (0241); action-conditioned control-dynamics prediction positive task audit/linear-saturated: 42 state + 40 action → 42 target, linear test MSE 0.000164 vs copy 0.000896 (ratio 0.183), cosine 0.999780 vs 0.998745, action sensitivity 0.009892; MLP weaker (0.0327); shift linear MAE/cosine beat copy but MSE tied/slightly worse; replay exact; 7/7 gates (0242); event-focused nonlinear dynamics mixed (9/11 gates; H7/H8 fail): 12×12 event-rich regime, 47.4% test event windows, event hybrid test MSE 0.009772 vs linear 0.151789 / copy 0.246273 (event 0.020339 vs 0.241844; non-event 0.000237 vs copy 0.001569), shift-wind overall 0.038182 beats copy/linear but event ratio 0.314× misses 0.25×, shift-speed 0.107962 beats copy but loses to linear 0.091665 and non-event 0.087028; replay exact (0248) |
| Partial observability | local scaffold (0167); blocked (0168): local 1.00 vs PD 0.05; offset gap (0170): local 1.00 vs PD 0.15; target hidden (0172): search 1.00, hidden 20/20; random target (0173): sweep 1.00, hidden 20/20 |
| Multi-agent | two-target task audit (0181: sweep 1.00); joint BC/DAgger (0182: 0.50 → 1.00); scout/follower one-report (0183: 1.00 vs 0.00); receiver BC/DAgger 1.00, saturated (0184); partial-coordinate report 1.00 vs 0.00 (0185); learned partial receiver BC 0.00 → DAgger 1.00 (0186); noisy partial report band 1.00 vs single 0.65 vs no-report 0.00 (0187); feed-forward noisy receiver BC 0.55 → DAgger 0.70, closed (0188); GRU noisy receiver BC 0.20 → DAgger 1.00 (0189); moving-target delayed report lead 1.00 vs naive 0.00 (0190); learned moving-target BC 1.00, saturated (0191); flat delay sweep 0–90 (0192); fast delay regime lead 1.00→0.45 (0193); long-delay DAgger 0.80/0.50 vs lead 0.60/0.45 (0194); bouncing-target lead 1.00 vs stale 0.00 (0195); learned bouncing BC 1.00, saturated (0196); bouncing speed sweep stale 0.00 at ≥0.6 (0197); cross-speed learned receiver mean 0.01 (0198); multi-speed mean 0.889, held-out 0.3 fails (0199); dense-speed DAgger 1.00 at all 17 speeds (0200); delay × speed grid lead 1.00 24/25 cells (0201); cost-aware precision learned matches oracle net 8.3665 vs always-state 7.3665 (0202); noisy partial-observation precision learned net 8.3126 vs always-state 7.4126 (0203); full view geometry leak found; leak-free net 8.1126 at noise ≤1 → 7.1115 at noise 10, below always-state (0204); threshold sweep: no single threshold spans noise, 16-seed calibration mixed (0205); N=256 full-cutoff never regresses vs fixed 0.20, +0.40/+0.80 noise 10/12 (0206); crossing-swap separation task-layer only: sep-aware 1.00/0 violations/min sep 9.94 vs independent 0.00/1.00/0.005 (0207); BC 0.10/0.55 violations → DAgger 0.95/0 violations/min sep 9.90 (0208); geometry robustness: interior 0.90/0 violations, boundary lanes 0.55/0.40/0 violations, teacher 1.00 (0209); geometry-coverage DAgger 1.00/0 violations all six variants, coverage BC 0.10–0.35 (0210); factored local BC 0.65 → DAgger 0.90/0 violations/min sep 9.77 (0211); local policy geometry shifts 0.85–1.00/0 violations without coverage training vs central control 0.55/0.40 edges (0212); sensor-range retrained 0.95–1.00 at 20–100, range-60 transfer 0.00 at 20 and 0.35 at 80/100 (0213); range-augmented local DAgger 1.00/0 violations at all masks 20–100 (0214); threshold sweep: sep8 teacher 1.00/local 0.85, sep10 0.85/0.65, sep12 0.20/0.00 (0215); opt-in canonical collision radius 1: independent collides 1.00/dies, sep-aware 1.00/0 collisions/min sep 9.94 (0216); collision-radius sweep: independent collides 1.00 at ≥0.5, teacher/local DAgger 1.00/0.90 through 8, break at 12 (0217); four-drone antipodal collision crossing: independent collides 1.00/dies, all-pairs sep-aware 1.00/0 collisions/min sep 7.81, hover/random fail (0218); shared 17-feature local BC/DAgger mixed/negative: BC 0.15 success/0.15 collisions, DAgger 0.75 success/0 collisions/min sep 5.96 vs teacher 0.95/9.8477, 3 gates fail (0219); settle-aware four-drone corridor swap: independent collides 1.00/dies, teacher 1.00/0 collisions/min sep 7.62, hover/random fail (0220); corridor local BC/DAgger with robust settle-7 teacher: teacher/DAgger 1.00/0 collisions/min sep 6.97, DAgger score 10.4181 vs teacher 10.4183, BC fails 0.00/1.00 collisions (0221); corridor geometry robustness mixed: interior/edge_lane_low 1.00, edge_lane_high 0.85, zero collisions/min sep ≥4.57, H5 boundary-degradation gate fails (8/9 gates, 0222); corridor geometry-coverage DAgger mixed: 1.00 on six training variants + lane held-outs (edge_high 0.60 → 1.00, edge mean 0.80 → 1.00), zero collisions/min sep ≥6.51, heldout_compact_x 0.30 vs control 0.90, H6 transfer fails (9/10 gates, 0223); 4-drone formation-convoy corridor task audit positive: formation teacher 1.00 task/world success / 0 collisions / 0 formation+corridor violations / min sep 9.43 / peak formation radius 8.85, independent collides 1.00/dies, generic separation-aware avoidance task 0.00 / violations 1.00 (world 0.25), hover/random fail (9/9 gates, 0224); formation-convoy local BC/DAgger: 17-feature local DAgger 1.00 task/world / 0 collisions / 0 violations / min sep 9.06 / score 10.3714 matches teacher, local BC fails 0.05 success/0.40 collisions, phase-aware 20-feature ablation also 1.00 but no benefit (min sep 8.59), 12/12 gates (0225); formation geometry robustness mixed: lane/formation-radius shifts 0.90–1.00 / 0 collisions / 0 violations, travel shifts keep zero collisions/min sep ≥5.60 but break formation constraint (wide_travel task 0.50, far_travel 0.00; peaks 12.53/16.16), H6 fails (9/10 gates, 0226); travel-span coverage DAgger 1.00 task/world / 0 collisions / 0 violations / min sep ≥7.82 on four training travel variants + three held-out travel shapes, control travel mean 0.4833, coverage BC 0.00, 10/10 gates (0227); local observation-noise robustness mixed: clean DAgger 1.00 at noise 0–0.02 → 0.00 at 0.2, noisy 48-episode BC/DAgger max-noise task 0.45/0.60 vs clean 0.00 but H7/H8 all-level robust gates fail due collisions/violations, 8/10 gates (RFC 0052, 0228); 4-frame noise-history filtering negative/mixed: stack BC/DAgger max-noise task 0.30/0.60 vs single 0.60/0.70, stack formation violations 0.40–0.70, H3–H6 fail (4/8 gates, 0229); actuation-delay contract/sweep mixed: teacher 1.00 through delay 25, breaks at 30; local DAgger 1.00 through 15, 0.90/violations 0.10 at 20, fails 25–30; local BC fails all; H6 fails (8/9 gates, RFC 0053, 0230); 4-drone moving-formation convoy task audit positive: moving teacher 1.00 task/world / 0 collisions / 0 formation+corridor violations / min sep 9.94 / peak formation radius 9.88, independent collides 1.00, generic avoidance 0.00 task / 1.00 violations, hover/random fail, all 9 gates (RFC 0048, 0231); 4-drone moving-formation local BC/DAgger positive with neutral phase ablation: 17-feature local DAgger 1.00 task/world / 0 collisions / 0 violations / min sep 9.90 / score 10.2617 matches teacher, local BC fails 0.00 success / 0.80 collisions; 20-feature phase-aware ablation also 1.00 (min sep 10.00, score 10.2615) no meaningful gain, all 12 gates (0232); moving-formation geometry/velocity robustness mixed/negative: default/small-formation/slow-target 1.00, lane shifts collide (low 0.15/0.85, high 0.70/0.30), travel fails collisions+formation constraints (0.85–1.00 collisions, 1.00 violations, peaks 16.28/22.94), large formation 0.65/0.35 collisions, fast target 0.00/1.00 collisions, reverse timeout, vertical corridor violations 1.00; mean BC 0.0000 vs DAgger 0.4091; teacher 1.00 all, independent 0.00/collisions 1.00 all; H5–H8 fail (7/11 gates, 0233); moving-formation coverage DAgger positive: 1.00 on 14/15 variants + 0.95 large_formation (0.05 formation violations, 0 collisions), mean coverage 0.9967 vs control 0.4733 vs coverage BC 0.0233, all four held-out variants 1.00, teacher 1.00 all, independent 0.00/collisions 1.00 all, all 13 gates (0234); moving-formation observation-noise robustness mixed: clean DAgger 1.00 at noise 0–0.02/0.10, 0.95 at 0.05, 0.50 at 0.20; noisy DAgger 0.75–0.80 with 0.15 collisions/0.10 violations all levels; noisy BC 0.40–0.70 with violations up to 0.60; H5/H7/H8 fail, 7/10 gates (0235); moving-formation actuation-delay sweep mixed: teacher 1.00/0/0 through delay 20, 0.95 at 25, breaks at 30; local DAgger 0.95 at 0–3, 1.00 at 5, 0.95 at 8–10, 0.85 at 12, 0.75/0.20 collisions at 15, 0.65/0.30 formation violations at 20 (peak 11.69), fails 25–30; local BC 0.00/0.05; H6 fails, 8/9 gates (RFC 0053, 0236); delay-augmented DAgger positive: 1.00 task/world / 0 collisions / 0 violations at every delay 0–20 including held-out {1,3,5,10,15}, robust mean 1.00 vs control 0.905 vs delayed BC 0.46, high-delay mean 1.00 vs control 0.80, fails 25–30, 12/12 gates (RFC 0053, 0237); moving-formation wind robustness mixed: wind DAgger 1.00 task/world / 0 collisions / 0 violations on all nine variants (five x-axis training + four held-out y/diagonal winds), control all 0.7444 / nonzero 0.7250, wind BC 0.0222; H3 default control and H9 nonzero improvement fail, 10/12 gates (0238); velocity-aware observation extrapolation negative: 17-feature local and 19-feature velocity-aware DAgger both mean 0.6125 on unseen velocities; H7/H8 fail, 8/10 gates (0239); extrapolation-velocity coverage DAgger positive: 15-variant coverage (11 base + four extrapolation velocities) 1.00 task/world / 0 collisions / 0 formation+corridor violations on all 9 evaluated variants incl four held-out velocities (min sep ≥6.94, peak ≤10.57), coverage extrap mean 1.00 vs control 0.6625 vs BC 0.0333, all 12 gates (0240); noise-augmented extrapolation-velocity coverage mixed: 8/11 gates (H5/H7/H8 fail), high-noise mean 0.00 → 0.88 and default/fast 1.00 across noise 0–0.2, but vertical/reverse/slow retain formation violations/collisions and zero-noise mean regresses to 0.84 vs control 0.99; noisy BC 0.12 (0241); offline recovery-flight-log control positive: clean teacher labels on perturbed trajectories (30 episodes cycling action perturbation levels {0,0.5,1.0,1.5}, 63,736 rows, zero online student queries) reach 1.00 task/world / 0 collisions / 0 violations / min sep 9.45 / score 10.2619 vs teacher 10.2618, while clean 30-episode log BC 0.00 and row-matched 43-episode clean BC 0.35; all 10 gates (0243); offline recovery-flight-log velocity coverage mixed: 8/10 gates (H5/H6 fail), recovery-log BC lifts 9-variant mean success from clean 0.0222 / matched 0.0000 to 0.5333 (extrap 0.6000, held-out 0.3625) and default to 0.95, but hard held-out variants remain unsafe (heldout_fast 0.15/0.85 collisions, heldout_vertical 0.45 task/1.00 world with 0.25 formation+0.50 corridor, heldout_reverse 0.05/0.20 collisions/0.50 formation; default 0.05 collisions) (0244); 2×-budget offline recovery-flight-log velocity coverage mixed: 8/10 gates (H5/H6 fail), recovery mean 0.9000 (clean 0.0111, matched 0.0000; extrap 0.8875, held-out 0.8875), six variants 1.00, heldout vertical 0.95 with 0.05 corridor, reverse 0.55/0.60 with collisions/formation/timeouts (min sep 0.96/1.09) (0245); reverse-weighted offline recovery coverage negative/mixed: 8/10 gates (H5/H6 fail), mean drops to 0.6111 (below uniform 0.9000), fast/vertical 0.60, extrap_reverse 0.10/0.90 collisions, heldout_reverse 0.00/1.00 collisions, only default/very-slow/slow-mid 1.00, clean/matched 0.0000 (0246); combined geometry and sensor-range coverage for crossing-swap positive: 6 geometries × 5 ranges training (90+2×90 episodes) reaches mean 0.9833 over 6×3 grid (all 18 combos ≥0.95, zero violations, min sep ≥8.64; range-mismatch 0.9875) vs control 0.3583 (range-mismatch 0.0542) and augmented BC 0.2306, closes item 55, replay exact; 10/10 gates (0247); no learned assignment |
| Robustness / OOD | wind (0177): nominal BC 0.15 → 1.00; multi-wind held-out 0.925 (0178); multi-direction BC mixed 0.60/0.475, DAgger 1.00 both (0179); noisy report band 1.00 vs single 0.65 (0187); moving-target delay lead 1.00 vs naive 0.00 (0190); standard delay sweep flat 0–90 (0192); fast regime lead 1.00→0.45 (0193); long-delay DAgger 0.80/0.50 vs lead 0.60/0.45 (0194); bouncing-target lead 1.00 vs stale 0.00 (0195); learned bouncing BC 1.00, saturated (0196); speed sweep stale 0.00 at ≥0.6 (0197); cross-speed learned receiver mean 0.01 (0198); multi-speed mean 0.889, held-out 0.3 fails (0199); dense-speed DAgger 1.00 at all 17 speeds (0200); delay × speed grid lead 1.00 24/25 cells (0201); noisy cost-aware reporter ±1.0 position noise learned net 8.3126 vs always-state 7.4126 (0203); geometry-leak audit: leak-free cost advantage lost at noise 10 (0204); threshold tradeoff: t=0.3 oracle at noise 0, t=0.05 beats always-state at noise 12; 16-seed calibration mixed (0205); N=256 full-cutoff stable, oracle at noise 0, +0.40/+0.80 at noise 10/12 (0206); separation geometry shifts: interior 0.90, boundary 0.55/0.40, 0 violations (0209); coverage DAgger recovers all six variants to 1.00/0 violations (0210); local sensor range 20–100 retrained 0.95–1.00, range-60 transfer fails at 20 and slows 80/100 (0213); range-augmented single policy 1.00/0 violations all masks (0214); separation threshold 8 margin ~1.6–1.8, threshold 12 breaks policies (0215); collision radius wide margin through 8, teacher/local DAgger drop at 10 and break at 12 (0217); corridor geometry shifts: interior/edge_lane_low 1.00, edge_lane_high 0.85, zero collisions/min sep ≥4.57 all variants, H5 boundary-degradation gate fails (0222); corridor geometry-coverage DAgger: six training variants + lane held-outs 1.00, edge_high 0.60 → 1.00, zero collisions/min sep ≥6.51, heldout_compact_x 0.30 vs control 0.90 (H6 fails, 0223); formation geometry shifts: lane/formation-radius 0.90–1.00/0 violations, travel keeps 0 collisions/min sep ≥5.60 but formation violations wide 0.50/far 1.00 (H6 fails, 9/10 gates, 0226); travel-span coverage DAgger recovers all four training + three held-out travel shapes to 1.00/0 collisions/min sep ≥7.82 vs control travel mean 0.4833 and coverage BC 0.00 (0227); local observation-noise robustness mixed: clean DAgger 1.00→0.05/0.00 across noise0–0.2, noisy BC/DAgger max-noise task 0.45/0.60 vs clean0.00 but collisions/violations remain and H7/H8 robust gates fail (8/10 gates, RFC 0052, 0228); 4-frame noise-history filtering negative/mixed: stack BC/DAgger max-noise 0.30/0.60 vs single 0.60/0.70, stack formation violations 0.40–0.70, H3–H6 fail (4/8 gates, 0229); actuation-delay contract/sweep mixed: deterministic queue/replay exact, teacher 1.00 through delay25, breaks at30; local DAgger 1.00 through15, 0.90/violations0.10 at20, fails25–30; H6 fails (8/9 gates, RFC 0053, 0230); moving-formation geometry/velocity coverage DAgger positive: 1.00 on 14/15 variants + 0.95 large_formation (0.05 formation violations, 0 collisions), mean coverage 0.9967 vs control 0.4733 vs BC 0.0233, all four held-out variants 1.00, 13/13 gates (0234); moving-formation observation-noise robustness mixed: clean DAgger 1.00 at noise 0–0.02/0.10, 0.95 at 0.05, 0.50 at 0.20; noisy DAgger 0.75–0.80 with 0.15 collisions/0.10 violations all levels; noisy BC 0.40–0.70 with violations up to 0.60; H5/H7/H8 fail, 7/10 gates (RFC 0052, 0235); moving-formation actuation-delay sweep mixed: teacher 1.00/0/0 through delay 20, 0.95 at 25, breaks at 30; local DAgger 0.95 at 0–3, 1.00 at 5, 0.95 at 8–10, 0.85 at 12, 0.75/0.20 collisions at 15, 0.65/0.30 formation violations at 20 (peak 11.69), fails 25–30; local BC 0.00/0.05; H6 fails, 8/9 gates (RFC 0053, 0236); delay-augmented DAgger positive: 1.00 task/world / 0 collisions / 0 violations at every delay 0–20 including held-out {1,3,5,10,15}, robust mean 1.00 vs control 0.905 vs delayed BC 0.46, high-delay mean 1.00 vs control 0.80, fails 25–30, 12/12 gates (RFC 0053, 0237); moving-formation wind robustness mixed: wind DAgger 1.00 task/world / 0 collisions / 0 violations on all nine variants (five x-axis training + four held-out y/diagonal winds), control all mean 0.7444 / nonzero 0.7250, wind BC 0.0222; H3 default control (0.90/0.10 collisions) and H9 nonzero improvement (+0.275 < +0.30) fail, 10/12 gates (0238); velocity-aware observation extrapolation negative: 17-feature local and 19-feature velocity-aware DAgger both mean 0.6125 on unseen velocities (fast 0.60 vs 0.35, vertical 0.85 vs 1.00, reverse 0.00 vs 0.10); H7/H8 fail, 8/10 gates (0239); extrapolation-velocity coverage DAgger positive: 15-variant coverage (11 base + four extrapolation velocities) 1.00 task/world / 0 collisions / 0 formation+corridor violations on all 9 evaluated variants incl four held-out velocities (min sep ≥6.94, peak ≤10.57), coverage extrap mean 1.00 vs control 0.6625 vs BC 0.0333, all 12 gates (0240); noise-augmented extrapolation-velocity coverage mixed: 8/11 gates (H5/H7/H8 fail), high-noise mean 0.00 → 0.88 and default/fast 1.00 across noise 0–0.2, but vertical/reverse/slow retain formation violations/collisions and zero-noise mean regresses to 0.84 vs control 0.99; noisy BC 0.12 (0241); event-focused dynamics shifts: wind hybrid overall beats copy/linear but event ratio 0.314× misses 0.25×; speed shift hybrid 0.107962 beats copy 0.129347 but loses to linear 0.091665 and non-event 0.087028 (9/11 gates, H7/H8 fail, 0248) |
| Uncertainty / calibration | noisy sensors, model error; threshold tradeoff + mixed 16-seed calibration (0205); 256-seed full-cutoff stable + oracle at noise 0 (0206); local observation-noise contract + clean/noisy BC/DAgger (0228): clean DAgger 1.00 at noise 0–0.02 → 0.00 at 0.2, noisy max-noise task 0.45/0.60 but all-level robust gates fail; 4-frame noise-history filtering negative/mixed, stack task 0.30/0.60 vs single 0.60/0.70, H3–H6 fail (0229); moving-formation geometry/velocity robustness mixed/negative: default/small-formation/slow-target 1.00 vs lane/travel/large/fast/reverse/vertical degradation (collisions up to 1.00, formation/corridor violations up to 1.00), mean BC 0.0000 vs DAgger 0.4091, teacher 1.00 all, H5–H8 fail (7/11 gates, 0233) |
| Offline / imitation | full-data BC saturates (0169); limited-data BC 0.60 → DAgger 1.00 (0171); randomized search BC 0.05 → DAgger 1.00 (0174); 4-frame BC 0.50 (0175); 20-episode GRU BC 0.70 (0176); true online GRU BC 0.00 (0180); crossing-swap BC 0.10 → DAgger 0.95 / 0 violations (0208); coverage DAgger 1.00 all six variants vs coverage BC 0.10–0.35 (0210); factored local BC 0.65 → DAgger 0.90 (0211); local default-only DAgger 0.85–1.00 across six geometry variants (0212); 4-drone local BC 0.15 → DAgger 0.75 success/0 collisions but misses 0.80 success and near-teacher gates (0219); corridor local BC 0.00/1.00 collisions → DAgger 1.00 success/0 collisions/min sep 6.97 matching teacher (0221); corridor geometry robustness mixed: mean BC 0.0083, DAgger 0.975, interior 1.00 vs edge 0.925 (H5 fails, 0222); corridor geometry-coverage DAgger mixed: coverage BC 0.3056, coverage DAgger 0.9222, training/lane held-outs 1.00 but compact_x 0.30 (H6 fails, 0223); formation-convoy local BC 0.05 success/0.40 collisions → DAgger 1.00/0 collisions/min sep 9.06 matching teacher; phase-aware ablation also 1.00 but no benefit (min sep 8.59) (0225); formation geometry robustness mixed: mean BC 0.0143 vs DAgger 0.7714, lane/radius shifts 0.90–1.00, travel shifts 0.50/0.00 due formation violations (H6 fails, 0226); travel-span coverage DAgger coverage BC 0.00 vs DAgger 1.00, control travel mean 0.4833, training/held-out travel shapes 1.00/0 violations (0227); local observation-noise robustness mixed: clean BC 0.00 all levels, noisy BC/DAgger 48-episode partial high-noise recovery (max-noise task 0.45/0.60 vs clean 0.00) but all-level robust gates fail due collisions/violations (0228); 4-frame noise-history filtering negative/mixed: single vs stack max-noise task 0.60/0.70 vs 0.30/0.60, stack formation violations 0.40–0.70, H3–H6 fail (0229); moving-formation local BC 0.00 success / 0.80 collisions → DAgger 1.00 / 0 collisions / 0 violations / min sep 9.90 matching teacher; 20-feature phase-aware ablation also 1.00 / 0 violations (min sep 10.00) but no meaningful gain, 12/12 gates (0232); moving-formation geometry/velocity robustness mixed/negative: local BC 0.0000 vs default-only DAgger 0.4091 (default/small-formation/slow-target 1.00; lane/travel/large/fast/reverse/vertical degrade), H5–H8 fail, 7/11 gates (0233); moving-formation coverage DAgger positive: coverage BC 0.0233 vs coverage DAgger 0.9967 vs control 0.4733, four held-out variants 1.00, 13/13 gates (0234); moving-formation observation-noise robustness mixed: clean BC 0.00 all levels, noisy BC/DAgger partial max-noise recovery (noisy DAgger 0.50→0.80 but 0.15 collisions/0.10 violations all levels; noisy BC 0.40–0.70 with violations up to 0.60), H5/H7/H8 fail, 7/10 gates (0235); moving-formation actuation-delay sweep mixed: teacher 1.00/0/0 through delay 20, 0.95 at 25, breaks at 30; local DAgger 0.95 at 0–3, 1.00 at 5, 0.95 at 8–10, 0.85 at 12, 0.75/0.20 collisions at 15, 0.65/0.30 formation violations at 20 (peak 11.69), fails 25–30; local BC 0.00/0.05; H6 fails, 8/9 gates (0236); delay-augmented DAgger positive: 1.00 task/world / 0 collisions / 0 violations at every delay 0–20 including held-out {1,3,5,10,15}, robust mean 1.00 vs control 0.905 vs delayed BC 0.46, high-delay mean 1.00 vs control 0.80, fails 25–30, 12/12 gates (0237); moving-formation wind robustness mixed: wind DAgger 1.00 task/world / 0 collisions / 0 violations on all nine variants (five x-axis training + four held-out y/diagonal winds), control all 0.7444 / nonzero 0.7250, wind BC 0.0222; H3 default control and H9 nonzero improvement fail, 10/12 gates (0238); velocity-aware observation extrapolation negative: 17-feature local and 19-feature velocity-aware DAgger both mean 0.6125 on unseen velocities (fast 0.60 vs 0.35, vertical 0.85 vs 1.00, reverse 0.00 vs 0.10); H7/H8 fail, 8/10 gates (0239); extrapolation-velocity coverage DAgger positive: 15-variant coverage (11 base + four extrapolation velocities) 1.00 task/world / 0 collisions / 0 formation+corridor violations on all 9 evaluated variants incl four held-out velocities (min sep ≥6.94, peak ≤10.57), coverage extrap mean 1.00 vs control 0.6625 vs BC 0.0333, all 12 gates (0240); noise-augmented extrapolation-velocity coverage mixed: 8/11 gates (H5/H7/H8 fail), high-noise mean 0.00 → 0.88 and default/fast 1.00 across noise 0–0.2, but vertical/reverse/slow retain formation violations/collisions and zero-noise mean regresses to 0.84 vs control 0.99; noisy BC 0.12 (0241); offline recovery-flight-log control positive: clean teacher labels on perturbed trajectories (30 episodes cycling action perturbation levels {0,0.5,1.0,1.5}, 63,736 rows, zero online student queries) reach 1.00 task/world / 0 collisions / 0 violations / min sep 9.45 / score 10.2619 vs teacher 10.2618, while clean 30-episode log BC 0.00 and row-matched 43-episode clean BC 0.35; all 10 gates (0243); offline recovery-flight-log velocity coverage mixed: 8/10 gates (H5/H6 fail), recovery-log BC lifts 9-variant mean success from clean 0.0222 / matched 0.0000 to 0.5333 (extrap 0.6000, held-out 0.3625) and default to 0.95, but hard held-out variants remain unsafe (heldout_fast 0.15/0.85 collisions, heldout_vertical 0.45 task/1.00 world with 0.25 formation+0.50 corridor, heldout_reverse 0.05/0.20 collisions/0.50 formation; default 0.05 collisions) (0244); 2×-budget offline recovery-flight-log velocity coverage mixed: 8/10 gates (H5/H6 fail), recovery mean 0.9000 (clean 0.0111, matched 0.0000; extrap 0.8875, held-out 0.8875), six variants 1.00, heldout vertical 0.95 with 0.05 corridor, reverse 0.55/0.60 with collisions/formation/timeouts (min sep 0.96/1.09) (0245); reverse-weighted offline recovery coverage negative/mixed: 8/10 gates (H5/H6 fail), mean drops to 0.6111 (below uniform 0.9000), fast/vertical 0.60, extrap_reverse 0.10/0.90 collisions, heldout_reverse 0.00/1.00 collisions, only default/very-slow/slow-mid 1.00, clean/matched 0.0000 (0246); combined geometry and sensor-range coverage for crossing-swap positive: 6 geometries × 5 ranges training (90+2×90 episodes) reaches mean 0.9833 over 6×3 grid (all 18 combos ≥0.95, zero violations, min sep ≥8.64; range-mismatch 0.9875) vs control 0.3583 (range-mismatch 0.0542) and augmented BC 0.2306, closes item 55, replay exact; 10/10 gates (0247) |
| Planning | blocked obstacle (0168), offset-gap wall (0170), target search (0172), randomized sweep (0173); receding horizon open |
| Efficiency | control-loop compute, sample cost |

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
| Multi-agent RL | coordination/communication | centralized assignment and recall (debug); learned assignment hybrid partial (0142); terrain end-to-end partial (0143); shared bay baseline positive (0149); factored BC negative (0150); assignment hybrid positive (0151); factored-Q pilot collapsed (0152); centralized critic mixed (0153); slot critic positive (0154); combined/co-trained pilots negative (0155/0156); learned movement positive (0157); 40-seed stable (0158); local view valid (0159); local movement parity (0160); local assignment negative (0161); report memory control (0162); report channel valid (0163); learned reporter negative (0164); line closed diagnostic (0066); one-shot shared-kit control (0148 pilot) | shared resources, partial views, larger local views, end-to-end sequential control | multi-agent workers / partial-view control |
| Causal models | interventions and counterfactuals | removal, root-cause diagnosis, edge recovery, active intervention (`factory-v0.15`), learned acquisition negative (0144), VOI near-tie (0145), 16-node active scale (0146), learned VOI negative (0147), confounder robustness, pair-level latent edges, latent clusters, hidden-node identity (`factory-v0.19`), overlapping children (challenge 0136–0139) and full latent graph (challenge 0140) | latent-edge direction, deployable latent identity, hidden interventions | hidden interventions / structural equations |
| Generative models | distribution matching | grammar (0118), token n-gram/GRU negative (0119/0121), action-frequency (0120), neural action (0122), functional audit (0123), neural conditional mixed (0124), structural features (0125), graph/tree (0126) | world-level throughput/backpressure | line closed at the recorded budgets |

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
| Adaptive intervention (implemented 0110; learned acquisition negative 0144; VOI near-tie 0145; 16-node scale positive 0146; learned VOI negative 0147) | active selection, budget allocation | intervention selection | medium | medium | **P1** |
| Latent-confounder robustness (implemented 0111) | hidden confounding | confounder-robust edge recovery | medium | medium | **P1** |
| Latent-edge recovery (implemented 0112) | latent pair structure | pair-level latent-edge recovery | medium | medium | **P1** |
| Latent-cluster recovery (implemented 0113) | latent group structure | cluster recovery | medium | medium | **P1** |
| Hidden-node identity recovery (frozen `factory-v0.19`) | hidden nodes, unknown count/sets | hidden sets (frozen); overlap/full-graph lines closed | medium | high | **frozen** |
| Multi-agent workers/vehicles | coordination, communication, credit assignment, partial views | cooperative control, communication limits, agent failure | low | high | **P1** |
| Deep/offline RL with a different objective | sample efficiency, credit assignment | control under shift | medium | high | **P2** |
| Routing / trains / long-distance logistics | long-horizon planning, nonlocal dependencies | routing, build-order, throughput under delay | low | medium | **P2** |
| Adversarial disruptions / sabotage | robustness, recovery, anomaly detection | attack/repair, anomaly detection | medium | medium | **P3** |
| Weather/environment effects | distribution shift, sensor/power robustness | shifted prediction and control | medium | medium | **P3** |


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
- PPO on order control (0115/0141): 247.3/1.00 at 100k (H1/H3 fail); 259.45/1.00 at 300k (all gates pass, but shallow: +2.3 over BC, still below value/EDF, tied with Q). Do not extend the budget without a new pre-registration.
- POMDP maintenance (0101): challenge; H3 not lowered.
- Merge-topology (0102): challenge; H3 not lowered.
- Free-form junction control (0131–0133): scripted split 36 vs random 10.84;
  CEM search negative (0/64 sequences at the ceiling); build-order effect is
  3 gears. Closed at the recorded budget.
- Latent-node identity and latent-graph structure (0134–0140): count-aware
  hidden-node identity is frozen as `factory-v0.19`; overlapping children,
  factor/NMF, oracle/learned residualization, and full latent-graph skeleton
  recovery are closed as challenges.

## Next

1. **End-to-end learned multi-agent control under partial views** is the
   strongest open method axis. The 0142 hybrid uses scripted movement; 0143
   terrain end-to-end is positive but still trails scripted. Joint-action BC is
   negative. A new pre-registration can test a larger local view, a learned map
   encoder, or shared resources.
2. **Deep RL at 300k is positive but shallow**; a different objective or a
   further budget is a separate pre-registration, not a retune.
3. **Causal latent structure is closed** through 0140: hidden-node identity is
   frozen (`factory-v0.19`); overlap, factor, residualization, and full-graph
   lines are challenges. Do not retune them.
4. **The generative and junction/control lines are closed** (0118–0133); a new
   mechanism or representation needs a new pre-registration.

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

- Can learned multi-agent policies or a larger deep-RL budget produce a
  discriminating result, now that the latent-graph lines are closed
  (0136–0140)? 0112/0113/0134–0140 are partial latent tasks.
- Does a different acquisition objective or graph family beat active-low?
  Degree-proxy and VOI are negative at 10 nodes (0144/0145) and VOI is negative
  at 16 nodes (0147); active-low remains the standard (0146: +0.037 at 16
  nodes). A different objective, graph family, or latent-node design is open.
- Does an end-to-end MPNN improve on the 0108 graph-feature baseline, or is the
  hand-crafted distance/message feature set sufficient?
- Can a learned multi-agent policy beat scripted triage on a larger,
  randomized layout? The shared bay is valid (0149); factored BC is negative
  (0150), the assignment hybrid is positive (0151: 46.0/0.88), the factored-Q
  pilot collapsed (0152), the one-shot assignment critic is mixed (0153), the
  per-step slot critic is positive (0154: 75.6/1.00), combined/co-trained pilots
  are negative (0155/0156), and learned movement is positive (0157: 80.8/1.00;
  0158 40-seed: 88.7/1.00). Phase 2a local views are valid (0159: local assigned
  69.6/0.80 vs full oracle 84.4/1.00), and learned local movement is at parity
  (0160: 69.6/0.80), learned local assignment collapses (0161: 30.8/0.48), and
  report memory is a control (0162), and the Phase 2c per-crew report channel is
  valid (0163: report greedy 53.6/0.68 vs union 69.6/0.80, communication cost
  16.0), but the learned joint reporter is negative (0164: 20.8/0.20). The
  shared-bay method line is **closed as diagnostic** (0066); no freeze. A future
  new game/content mechanic or a proper actor-critic at a much larger budget
  requires a separate scope decision. The one-shot shared-kit task is a control
  (0148 pilot).
- Can a BC/search policy close the 0133 3-gear order gap, or is the env still
  too shallow (random max 29 vs flow 31)? No task is frozen.
- Is a larger deep/offline RL budget worth a new pre-registration?

## Maintenance

Update this map when a task is added, retired, or found saturated. Keep it short
enough to read in one sitting and specific enough to choose the next mechanic
without another strategy debate.
