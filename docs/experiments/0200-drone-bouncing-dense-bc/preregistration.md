# Experiment 0200 — Dense-speed learned bouncing receiver

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / dense-speed training for the bouncing receiver
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_dense_bc.py`
- **CLI:** `python -m fabline drone-bouncing-dense-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0079, experiments 0197–0199

## Question

Does training on a 0.1 speed grid (0.2–1.0) close the held-out 0.3 pocket from
0199 and generalize to fresh seeds and midpoint speeds 0.25–0.95?

## Pilot (disclosed)

Trained on speeds 0.2–1.0 in 0.1 steps with 10 teacher episodes and 2 DAgger
rounds ×10 per speed; evaluated on fresh pilot seeds 130150–130169:

- DAgger: 1.00 at all 17 speeds (nine train + eight midpoints).
- BC: 0.90–1.00 at all speeds.
- Teacher: 1.00 at all speeds.
- Cross-speed mean: 1.00; rows 32,101 / 102,374; 163.0 s.

The formal block uses fresh eval seeds 140150–140169 and the same training
budget. All pilot seeds are held out from the formal evaluation.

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

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher all speeds | teacher ≥0.80 at every eval speed |
| H2 train-speed DAgger | DAgger ≥0.80 at all nine train speeds |
| H3 midpoint DAgger | DAgger ≥0.80 at all eight midpoints |
| H4 cross-speed mean | DAgger mean over all 17 eval speeds ≥0.80 |
| H5 one report | exactly 1 per episode |
| H6 replay/hash | exact at speed 1.0 |
| H7 cost | rows/training seconds reported |

## Freeze rule

- All gates pass: dense-speed training closes the speed pockets; no automatic
  benchmark freeze.
- H1 fails: task/teacher regression; stop.
- H2 fails: dense training breaks a train speed; report the negative result.
- H3/H4 fail: midpoint generalization fails; report the negative result and do
  not tune on test.
- H5–H7 fail: reporting/determinism issue; fix before interpreting.
- Do not tune MLP size, DAgger budget, train/eval speeds, observation features,
  controller gains, seeds, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim general speed robustness beyond this sweep.
- Add a learned reporter, noise, assignment, or collision here.
- Mix drone and factory scores.
