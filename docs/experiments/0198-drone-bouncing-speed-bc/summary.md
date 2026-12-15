# Experiment 0198 — Cross-speed learned bouncing receiver

- **Status:** complete (negative cross-speed generalization; in-distribution
  works; no benchmark freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / speed generalization of a learned receiver
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_speed_bc.py`
- **CLI:** `python -m fabline drone-bouncing-speed-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0079, experiments 0196–0197

## Result in one paragraph

**The learned bouncing receiver is speed-specific.** Trained at speed 0.6, it
reaches **1.00 at 0.6** but **0.00–0.20 at every other speed**; DAgger's
cross-speed mean is **0.01**, and all non-0.6 speeds fail H3/H4. The scripted
teacher remains **1.00 at every speed**. One report, exact replay, and cost
gates pass; in-distribution DAgger passes. Cross-speed generalization fails
despite the report velocity being in the 31-feature observation. No benchmark
freeze.

## Method

- Train task: bouncing task at speed 0.6, target `(98, 50)`, delay 30, no
  obstacles, 800 steps, `kp=1.0`.
- Receiver observation: 31 features from 0196, including reported velocity.
- Teacher: scripted `BouncingLeadPolicy`.
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 20 teacher episodes (seeds 31000–31019); 2 DAgger rounds ×20
  (seeds 32000–32019, 33000–33019), all at speed 0.6.
- Evaluation: seeds 110150–110169 at speeds 0.2, 0.4, 0.5, 0.6, 0.8, 1.0;
  teacher, BC, and DAgger.
- Replay: speed 0.6, learned DAgger policy.

## Formal results

| Speed | Teacher | BC | DAgger |
|---:|---:|---:|---:|
| 0.2 | 1.00 | 0.00 | 0.00 |
| 0.4 | 1.00 | 0.20 | 0.05 |
| 0.5 | 1.00 | 0.05 | 0.00 |
| 0.6 | 1.00 | **1.00** | **1.00** |
| 0.8 | 1.00 | 0.00 | 0.00 |
| 1.0 | 1.00 | 0.00 | 0.00 |

Cross-speed DAgger mean: **0.01**. Rows: 7,264 teacher / 21,560 after two DAgger
rounds; 87.1 s. Replay: seed 110150, speed 0.6, 340 actions, hash
`fa1addfcfd176e4bf9fae1a21049d396690ed1a41514dc50a8ac9c7fe032d9b1`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher all speeds | ≥0.80 all | **pass**, 1.00 |
| H2 in-distribution DAgger | 0.6 ≥0.80 | **pass**, 1.00 |
| H3 cross-speed mean | non-0.6 mean ≥0.80 | **fail**, 0.01 |
| H4 cross-speed every speed | ≥0.80 all non-0.6 | **fail**, 0.00–0.05 |
| H5 one report | exactly 1 per episode | **pass** |
| H6 replay/hash | exact at 0.6 | **pass** |
| H7 cost | rows/seconds reported | **pass** |

`positive = false`; no benchmark freeze.

## Interpretation

- **In-distribution works; cross-speed does not.** The policy learns a narrow
  speed-specific mapping and fails even at nearby speeds (0.5/0.8).
- **The velocity feature alone is not enough.** The observation includes
  normalized reported velocity, but the MLP does not generalize over the range
  from single-speed training.
- **BC/DAgger both overfit.** BC cross-speed is 0.00–0.20; DAgger does not fix
  it.
- **The scripted teacher is robust across speeds.** 1.00 at every speed; the
  failure is a learned-policy generalization gap, not a task ceiling.
- **This is one start, delay, and controller.** Not a general speed-robustness
  result.
- **No benchmark freeze.**

## Next

1. Multi-speed training is 0199: train speeds 1.00, held-out 0.7/0.9 1.00,
   held-out 0.3 0.00; mixed.
2. Dense-speed/phase-aware training, under a new pre-registration.
3. A delay × speed grid, or a learned reporter with a report cost.
4. Do not tune MLP size, DAgger budget, training speed, eval speeds, observation
   features, controller gains, seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-bouncing-report.md`](../../tasks/drone-bouncing-report.md)
- Raw results: `results/drone-bouncing-speed-bc/` (ignored)
