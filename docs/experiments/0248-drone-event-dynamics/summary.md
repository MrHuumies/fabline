# Experiment 0248 — Event-focused nonlinear drone control-dynamics prediction

- **Status:** complete (**mixed**: 9/11 gates pass; H7/H8 fail. In-distribution
  event-rich prediction is strongly positive: event-aware hybrid test MSE
  **0.00977** vs linear 0.15179 and copy 0.24627, event MSE 0.02034 vs 0.24184,
  non-event 0.000237 vs copy 0.001569. Unseen-wind shift hybrid all MSE 0.03818
  beats copy 0.24808 and linear 0.15547, but hybrid event MSE 0.07620 misses
  the ≤0.25× linear-event threshold (0.314×). Unseen-speed shift hybrid all
  MSE 0.10796 beats copy 0.12935 but loses to linear 0.09166, and non-event
  MSE degrades to 0.08703 vs copy 0.00124. No retuning; no benchmark freeze;
  frozen `drone-v0.1` untouched)
- **Date:** 2026-12-24
- **Type:** world #2 / event-focused nonlinear control-dynamics task audit
- **Task:** `world.drone.event-dynamics.v1` (task-layer prediction wrapper)
- **Code:** `src/fabline/harness/drone_event_dynamics.py`
- **CLI:** `python -m fabline drone-event-dynamics`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0046, RFC 0050, ADR 0067, ADR 0126, ADR 0132,
  experiments 0242, 0247

## Result in one paragraph

**Event-focused dynamics exposes a real nonlinear event gap in-distribution,
but the structured event hybrid does not clear both pre-registered OOD shift
gates.** On fresh seeds 830150–830224 (8,225 train / 4,189 test / 3,431
shift-wind / 4,124 shift-speed rows; 44.1 s), 47.4% of test 5-tick windows
contain at least one discrete event (target wall reflection, drone wall clamp,
or collision death). Copy and linear both fail on event windows (MSE
**0.51746** and **0.24184**); MLP is weaker (test 0.31737). The event-aware
hybrid cuts test all-window MSE to **0.00977** (0.040× copy, 0.064× linear),
event MSE to **0.02034** (0.084× linear), and non-event MSE to **0.000237**
(better than copy 0.001569), with test cosine 0.99428. On unseen diagonal-wind
shift, hybrid all MSE is **0.03818** vs copy 0.24808 and linear 0.15547, and
hybrid event MSE is 0.07620 vs linear 0.24299 — overall much better, but the
event ratio is 0.314, missing the pre-registered ≤0.25 threshold (H7 fail). On
unseen speed-4 target shift, hybrid all MSE is 0.10796 (better than copy
0.12935) but worse than linear 0.09166 (H8 fail), and its non-event MSE
degrades to 0.08703 vs copy 0.00124 because the gate classifier extrapolates
poorly to the unseen target speed. Replay is exact (seed 830180, 300 actions,
hash `d567dce8f533910c0f45d116f0343a69da76b1bb5322aa24d6130e86d844a45d`);
`positive = false` (9/11 gates); no retuning; frozen `drone-v0.1` untouched;
no benchmark freeze.

## Pilot (disclosed)

Pilot seeds: train `820150–820179`, test `820180–820194`, shift-wind
`820195–820209`, shift-speed `820210–820224`; formal seeds `830150–830224`
were not inspected before pre-registration. Contract: 4 drones, 12×12 plane,
dt 0.05, 300 ticks/episode, collision radius 1.0, base target velocities
`{(5,0), (-5,0), (0,5), (0,-5)}`, shift-speed target velocities
`{(4,0), (-4,0), (0,4), (0,-4)}`; train/test/shift-speed cycle base winds
`{(0,0), (±0.2,0), (0,±0.2)}`, shift-wind cycles unseen diagonals
`{(0.2,0.2), (-0.2,0.2), (0.2,-0.2), (-0.2,-0.2)}`; random uniform actions
seeded by `(seed, 0x51F7)`; 5-tick windows exclude terminal transitions.
Pilot 57.6 s; rows train 8,501 (47.2% event windows), test 4,158 (46.7%),
shift-wind 3,777 (55.8%), shift-speed 4,235 (41.5%).

| Split | Method | MSE | MAE | Cosine | Event MSE | Non-event MSE |
|---|---|---:|---:|---:|---:|---:|
| test | copy | 0.245620 | 0.067971 | 0.862951 | 0.524557 | 0.001645 |
| test | linear | 0.161319 | 0.103046 | 0.906129 | 0.245596 | 0.087605 |
| test | mlp | 0.357732 | 0.211680 | 0.811751 | 0.426534 | 0.297552 |
| test | event_hybrid | **0.003465** | **0.008815** | **0.998058** | **0.006792** | **0.000556** |
| shift-wind | copy | 0.249472 | — | — | 0.445859 | 0.001695 |
| shift-wind | linear | 0.156598 | — | — | 0.215556 | 0.082212 |
| shift-wind | event_hybrid | **0.004878** | — | — | **0.007943** | 0.001011 |
| shift-speed | copy | 0.129938 | — | — | 0.311505 | 0.001200 |
| shift-speed | linear | 0.098971 | — | — | 0.139223 | 0.070431 |
| shift-speed | event_hybrid | **0.077824** | — | — | **0.102180** | 0.060554 |

Pilot summary: hybrid test all MSE 0.003465 (ratios 0.014 vs copy, 0.021 vs
linear), event MSE 0.006792 (0.028× linear), non-event 0.000556 ≤ copy;
smooth non-event linear base MSE 0.000170 test / 0.000191 shift-wind /
0.000200 shift-speed. Gate classifier test accuracy 0.840 (recall 0.820, 314
false positives); shift-wind 0.812 (recall 0.810); shift-speed 0.765 (recall
0.857, 745 false positives). Hybrid test action sensitivity 0.008200 vs
linear 0.014611 and copy 0.0. Pilot replay exact: first test seed 820180, 300
actions, hash
`19ef24223952061d60f43bf7cb133c53a68eb3fb7a5d4f357c10da333e1cdf21`. All 11
pilot gates pass; formal design/gates unchanged and formal seeds fresh.

## Method

- Task `world.drone.event-dynamics.v1`: task-layer dataset wrapper over existing
  canonical `DroneWorld`; no canonical state/physics/action/replay change.
- Event-rich small-arena regime: 12×12 plane, fast axis-moving targets that
  reflect at bounds, random thrust, opt-in collision radius 1.0. Events
  recorded per canonical step: target reflection (target velocity sign flips),
  wall clamp (surviving drone with prior nonzero velocity ends on a plane
  boundary), and death (alive flips false, typically collision).
- Splits: train 30 episodes (830150–830179), test 15 (830180–830194),
  shift-wind 15 (830195–830209), shift-speed 15 (830210–830224).
  Train/test/shift-speed cycle base winds and speed-5 target velocities;
  shift-wind uses unseen diagonal winds; shift-speed uses unseen speed-4 target
  velocities with base winds.
- Base features: 42 state + 40 5-tick action = 82. Event features (130): 2
  wind + 10 per drone (normalized wall distances, min-wall distance, velocity
  components, absolute speeds, outward-wall speed) + 4 per drone pair
  (distance, closing speed, constant-velocity closest approach, close flag) +
  8 per target (position/wall distances/velocity components/outward-wall
  proxy) + 8 action-summary values per drone (mean/min/max/last per axis).
  All event features are computed only from the current state and action
  window.
- Baselines: copy; OLS linear on 82 base inputs; StandardScaler + 64×64
  MLPRegressor max_iter 300 random_state 0. Event hybrid: OLS linear base fit
  on non-event training windows, random-forest residual (50 trees,
  min_samples_leaf 2, random_state 0, all training windows, 130 event
  features) hard-gated by a random-forest event classifier (same budget,
  threshold 0.5).
- Metrics: all-window MSE/MAE/cosine with 200-sample bootstrap 95% CIs;
  event/non-event/event-type subset MSEs; exact replay on first test episode.

## Formal results (fresh seeds 830150–830224)

Rows: train 8,225 (30 episodes, 48.3% event windows), test 4,189 (15,
47.4%), shift-wind 3,431 (15, 49.8%), shift-speed 4,124 (15, 45.4%); 44.1 s.
Test windows containing events: target_reflect 1,381, wall_clamp 867, death
54. Replay exact: first test seed 830180, 300 actions, hash
`d567dce8f533910c0f45d116f0343a69da76b1bb5322aa24d6130e86d844a45d`.

| Split | Method | MSE | MAE | Cosine | MSE 95% CI |
|---|---|---:|---:|---:|---|
| test | copy | 0.24627344 | 0.06714081 | 0.86107036 | [0.23468663, 0.25669111] |
| test | linear | 0.15178919 | 0.09867205 | 0.91047680 | [0.14687613, 0.15583418] |
| test | mlp | 0.31737259 | 0.21757418 | 0.82157004 | [0.30798157, 0.32683523] |
| test | event_hybrid | **0.00977229** | **0.01021183** | **0.99428180** | [0.00786554, 0.01161560] |
| shift-wind | copy | 0.24808027 | 0.06971342 | 0.86267345 | [0.23495891, 0.25984523] |
| shift-wind | linear | 0.15546519 | 0.09975858 | 0.90882119 | [0.15016517, 0.16066231] |
| shift-wind | mlp | 0.36364586 | 0.22809927 | 0.80809001 | [0.35321682, 0.37871257] |
| shift-wind | event_hybrid | **0.03818173** | **0.01637139** | **0.98509406** | [0.02828148, 0.05034397] |
| shift-speed | copy | 0.12934693 | 0.04873371 | 0.90302052 | [0.12265729, 0.13634529] |
| shift-speed | linear | **0.09166495** | 0.08178522 | **0.93156435** | [0.08927840, 0.09403567] |
| shift-speed | mlp | 0.31860320 | 0.21245026 | 0.80506350 | [0.30809211, 0.32863998] |
| shift-speed | event_hybrid | 0.10796191 | **0.03744975** | 0.92774939 | [0.10085750, 0.11561225] |

### Event-subset MSE

| Split | Method | All | Event | Non-event | Target reflect | Wall clamp | Death |
|---|---|---:|---:|---:|---:|---:|---:|
| test | copy | 0.246273 | 0.517456 | 0.001569 | 0.741297 | 0.263546 | 0.153056 |
| test | linear | 0.151789 | 0.241844 | 0.070527 | 0.315849 | 0.161365 | 0.142091 |
| test | event_hybrid | 0.009772 | 0.020339 | 0.000237 | 0.026559 | 0.015898 | 0.052325 |
| shift-wind | copy | 0.248080 | 0.496614 | 0.001710 | 0.802252 | 0.238050 | 0.214092 |
| shift-wind | linear | 0.155465 | 0.242987 | 0.068706 | 0.347101 | 0.147729 | 0.183749 |
| shift-wind | event_hybrid | 0.038182 | 0.076199 | 0.000495 | 0.118941 | 0.033752 | 0.059797 |
| shift-speed | copy | 0.129347 | 0.283455 | 0.001243 | 0.472518 | 0.126993 | 0.161328 |
| shift-speed | linear | 0.091665 | 0.128963 | 0.060661 | 0.173060 | 0.090531 | 0.114973 |
| shift-speed | event_hybrid | 0.107962 | 0.133145 | 0.087028 | 0.153413 | 0.108313 | 0.060690 |

- Smooth linear base (fit only on non-event training rows) non-event MSE:
  0.000205 test, 0.000194 shift-wind, 0.000196 shift-speed.
- Gate diagnostics (threshold 0.5): test accuracy 0.868 / recall 0.881 / 317
  false positives; shift-wind 0.838 / 0.891 / 368 FP; shift-speed 0.788 /
  0.843 / 579 FP.
- Action sensitivity (test): copy 0.0, linear 0.013708, MLP 0.060899, hybrid
  0.007674.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 event-rich test | test event-window fraction ≥0.30 and all three event types present | pass, 0.4743; reflect 1,381 / clamp 867 / death 54 |
| H2 copy fails events | copy test event MSE ≥0.10 | pass, 0.517456 |
| H3 hybrid beats linear on events | hybrid test event MSE ≤0.25 × linear test event MSE | pass, 0.020339 vs 0.241844 (0.084×) |
| H4 hybrid beats copy/linear overall | hybrid test all MSE ≤0.25 × copy and ≤0.25 × linear test MSE | pass, 0.009772 vs 0.246273 (0.040×) / 0.151789 (0.064×) |
| H5 hybrid smooth non-event | hybrid test non-event MSE ≤ copy test non-event MSE | pass, 0.000237 vs 0.001569 |
| H6 action conditioning | linear and hybrid test action sensitivity ≥1e-5 | pass, 0.013708 / 0.007674 |
| H7 unseen-wind shift | hybrid shift-wind all ≤0.25 × copy and ≤0.25 × linear, and hybrid event ≤0.25 × linear event | **fail**: all 0.038182 ≤0.062020 copy and ≤0.038866 linear, but hybrid event 0.076199 >0.060747 (0.314× linear event) |
| H8 unseen-speed shift overall | hybrid shift-speed all ≤0.95 × copy and ≤0.95 × linear | **fail**: 0.107962 ≤0.95×copy 0.122879, but >0.95×linear 0.087082 (1.178× linear) |
| H9 baselines finite | all split MSE/MAE/cosine finite | pass |
| H10 replay/hash | exact (first test seed 830180) | pass |
| H11 cost | rows/seeds/features/horizon/seconds reported | pass |

`positive = false` (9/11 gates); no gates lowered; no retuning; no benchmark
freeze.

## Interpretation

- **In-distribution event-gap result is strong and honest.** Copy and linear
  fail on discrete events; the structured hybrid cuts test MSE by 96% vs copy
  and 94% vs linear, beats linear on event windows by 12×, and preserves
  smooth non-event accuracy better than copy. Event-rich canonical dynamics
  is a real nonlinear discriminator, unlike the linear-saturated 0242 regime.
- **Unseen-wind shift is mixed.** Overall MSE is much better than copy/linear
  (0.038 vs 0.248/0.155) and hybrid event MSE is 3.2× lower than linear, but
  the stricter 0.25× event threshold is missed (0.314×) because the residual
  gate/forest extrapolates imperfectly to diagonal winds. H7 fails honestly.
- **Unseen-speed shift is negative.** The hybrid still beats copy overall
  (0.108 vs 0.129), but loses to linear (0.092) and the gate classifier
  mis-fires (579 false positives), inflating non-event MSE to 0.087 vs copy
  0.00124 while the smooth base alone is 0.000196. Unseen target-speed regimes
  are a real boundary for this event-feature tree/forest model.
- **Pilot vs formal.** Pilot passed all 11 gates with unusually strong shift
  margins; formal shift-wind event ratio and shift-speed overall did not
  reproduce. Report the formal mixed result; do not tune forest budgets,
  thresholds, features, or seeds.
- **Outside frozen benchmark.** `drone-v0.1` untouched; no benchmark freeze.

## Next

1. Report mixed 0248 honestly: in-distribution event hybrid positive, OOD
   wind event threshold missed, OOD speed negative vs linear; do not retune
   0248 or 0242.
2. Future event-dynamics work would need a new pre-registration (e.g.,
   speed-aware training/curriculum or a different model family); model-based
   control remains open.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-event-dynamics.md`](../../tasks/drone-event-dynamics.md)
- RFC: [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- ADR: [`../../decisions/0132-drone-event-dynamics.md`](../../decisions/0132-drone-event-dynamics.md)
- Raw results: `results/drone-event-dynamics/` (ignored)
