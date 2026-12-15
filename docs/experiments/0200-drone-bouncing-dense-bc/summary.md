# Experiment 0200 — Dense-speed learned bouncing receiver

- **Status:** complete (positive dense-speed receiver; all gates pass; no
  benchmark freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / dense-speed training for the bouncing receiver
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_dense_bc.py`
- **CLI:** `python -m fabline drone-bouncing-dense-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0079, experiments 0197–0199

## Result in one paragraph

**Dense-speed training closes the speed pockets.** Trained on 0.2–1.0 in 0.1
steps and evaluated on fresh seeds 140150–140169 at 17 speeds (including
midpoints 0.25–0.95), DAgger reaches **1.00 at every speed**, with cross-speed
mean **1.00**. BC is **0.90–1.00**; the teacher is 0.95–1.00. All seven gates
pass, including held-out midpoints, one report, and exact replay. The 0.3 failure
from 0199 is gone. No benchmark freeze.

## Method

- Train speeds: 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0.
- Eval speeds: 0.2–1.0 in 0.05 steps (17 speeds), including held-out midpoints
  0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.95.
- Receiver observation: 31 features from 0196, including reported velocity.
- Teacher: scripted `BouncingLeadPolicy`.
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 10 teacher episodes per speed (seeds 31000 + speed index ×100);
  2 DAgger rounds ×10 per speed (seeds 32000/33000 + speed index ×100).
- Evaluation: seeds 140150–140169 at every eval speed; teacher, BC, DAgger.
- Replay: speed 1.0, learned DAgger policy.

## Formal results

| Speed | Teacher | BC | DAgger |
|---:|---:|---:|---:|
| 0.2 | 1.00 | 1.00 | **1.00** |
| 0.25 | 1.00 | 1.00 | **1.00** |
| 0.3 | 1.00 | 1.00 | **1.00** |
| 0.35 | 1.00 | 1.00 | **1.00** |
| 0.4 | 1.00 | 1.00 | **1.00** |
| 0.45 | 1.00 | 1.00 | **1.00** |
| 0.5 | 1.00 | 1.00 | **1.00** |
| 0.55 | 1.00 | 1.00 | **1.00** |
| 0.6 | 1.00 | 1.00 | **1.00** |
| 0.65 | 1.00 | 1.00 | **1.00** |
| 0.7 | 1.00 | 1.00 | **1.00** |
| 0.75 | 1.00 | 1.00 | **1.00** |
| 0.8 | 1.00 | 0.95 | **1.00** |
| 0.85 | 1.00 | 0.95 | **1.00** |
| 0.9 | 1.00 | 0.95 | **1.00** |
| 0.95 | 1.00 | 0.95 | **1.00** |
| 1.0 | 0.95 | 0.90 | **1.00** |

Rows: 32,101 teacher / 102,374 after two DAgger rounds; 172.2 s. Replay: seed
140150, speed 1.0, 516 actions, hash
`4fb70a722f7e5576ee82aa14c3770ec15ce3714627bfd32357108791ae1d66f7`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher all speeds | ≥0.80 all 17 | **pass**, 0.95–1.00 |
| H2 train-speed DAgger | ≥0.80 all nine | **pass**, 1.00 |
| H3 midpoint DAgger | ≥0.80 all eight | **pass**, 1.00 |
| H4 cross-speed mean | ≥0.80 | **pass**, 1.00 |
| H5 one report | exactly 1 per episode | **pass** |
| H6 replay/hash | exact at 1.0 | **pass** |
| H7 cost | rows/seconds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Dense coverage fixes the 0.3 pocket.** The 0199 failure at 0.3 is gone, and
  all midpoints generalize.
- **DAgger is fully robust in this sweep.** 1.00 at all 17 speeds; BC is slightly
  below at high speeds (0.90–0.95 at 0.8–1.0).
- **Fresh seed block.** Formal evaluation used seeds 140150–140169, separate
  from the pilot block 130150–130169.
- **One start, delay, and controller.** Not a general speed-robustness result
  beyond this sweep.
- **No benchmark freeze.**

## Next

1. Delay × speed grid is 0201: lead 1.00 in 24/25 cells, 0.85 at speed 1.0/delay
   60; stale 1.00 at 0.2/0.4 and 0.00 at 0.6+.
2. Cost-aware report precision is 0202: learned reporter matches oracle net
   8.3665 vs always-state 7.3665; always-position 0.50.
3. A phase-aware observation, turning-point sweep, or noisy reporter.
4. Do not tune MLP size, DAgger budget, train/eval speeds, observation features,
   controller gains, seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-bouncing-report.md`](../../tasks/drone-bouncing-report.md)
- Raw results: `results/drone-bouncing-dense-bc/` (ignored)
