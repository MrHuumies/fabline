# Experiment 0199 — Multi-speed learned bouncing receiver

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / multi-speed training for the bouncing receiver
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_multispeed_bc.py`
- **CLI:** `python -m fabline drone-bouncing-multispeed-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0079, experiments 0196–0198

## Question

Does mixing speeds in teacher/DAgger training fix the cross-speed failure from
0198? The 0198 receiver trained at 0.6 reached 1.00 at 0.6 but only 0.00–0.20
elsewhere. This experiment trains on six speeds and evaluates on those plus
held-out interpolation speeds 0.3, 0.7, and 0.9.

## Pilot (disclosed)

Trained on speeds 0.2, 0.4, 0.5, 0.6, 0.8, 1.0 with 10 teacher episodes and
2 DAgger rounds ×10 per speed; evaluated on pilot seeds 120150–120169:

| Speed | Success | Steps | Final distance |
|---:|---:|---:|---:|
| 0.2 | 1.00 | 287.8 | 0.72 |
| 0.3 | 1.00 | 525.0 | 0.65 |
| 0.4 | 1.00 | 346.6 | 0.73 |
| 0.5 | 1.00 | 362.4 | 0.74 |
| 0.6 | 1.00 | 362.0 | 0.79 |
| 0.7 | 1.00 | 369.8 | 0.83 |
| 0.8 | 1.00 | 380.4 | 0.82 |
| 0.9 | 1.00 | 427.8 | 0.86 |
| 1.0 | 0.85 | 524.8 | 0.92 |

Held-out interpolation speeds are 1.00. The formal block uses 20 episodes per
speed and the standard seeds.

## Method

- Train speeds: 0.2, 0.4, 0.5, 0.6, 0.8, 1.0.
- Eval speeds: the six train speeds plus held-out 0.3, 0.7, 0.9.
- Receiver observation: 31 features from 0196, including reported velocity.
- Teacher: scripted `BouncingLeadPolicy`.
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 20 teacher episodes per speed (seeds 31000 + speed index ×100);
  2 DAgger rounds ×20 per speed (seeds 32000/33000 + speed index ×100).
- Evaluation: seeds 110150–110169 at every eval speed; teacher, BC, DAgger.
- Replay: speed 1.0, learned DAgger policy.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher all speeds | teacher ≥0.80 at every eval speed |
| H2 train-speed DAgger | DAgger ≥0.80 at all six train speeds |
| H3 held-out interpolation | DAgger ≥0.80 at 0.3, 0.7, 0.9 |
| H4 cross-speed mean | DAgger mean over all eval speeds ≥0.80 |
| H5 one report | exactly 1 per episode |
| H6 replay/hash | exact at speed 1.0 |
| H7 cost | rows/training seconds reported |

## Freeze rule

- All gates pass: multi-speed training generalizes across the sweep; no
  automatic benchmark freeze.
- H1 fails: task/teacher regression; stop.
- H2 fails: multi-speed training breaks a seen speed; report the negative result.
- H3/H4 fail: interpolation/generalization fails; report the negative result and
  do not tune on test.
- H5–H7 fail: reporting/determinism issue; fix before interpreting.
- Do not tune MLP size, DAgger budget, train/eval speeds, observation features,
  controller gains, seeds, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim general speed robustness beyond this sweep.
- Add a learned reporter, noise, assignment, or collision here.
- Mix drone and factory scores.
