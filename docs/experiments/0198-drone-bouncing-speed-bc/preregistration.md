# Experiment 0198 — Cross-speed learned bouncing receiver

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / speed generalization of a learned receiver
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_speed_bc.py`
- **CLI:** `python -m fabline drone-bouncing-speed-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0079, experiments 0196–0197

## Question

Does a receiver trained at one target speed generalize across the bouncing speed
sweep? The teacher is 1.00 at every speed (0197), but the learned policy may
overfit to the training speed even though the report velocity is in the
observation.

## Pilot (disclosed)

Trained at speed 0.6 with 10 teacher episodes, 2 DAgger rounds ×10, MLP 2×64,
300 iterations, and pilot seeds 120150–120169:

| Speed | Learned DAgger success | Steps | Final distance |
|---:|---:|---:|---:|
| 0.2 | 0.00 | 800.0 | 21.01 |
| 0.4 | 0.20 | 695.4 | 6.87 |
| 0.5 | 0.05 | 775.6 | 6.32 |
| 0.6 | 1.00 | 356.0 | 0.78 |
| 0.8 | 0.00 | 800.0 | 7.34 |
| 1.0 | 0.00 | 800.0 | 10.67 |

In-distribution works; cross-speed fails. The formal block uses 20 teacher
episodes and the standard seeds.

## Method

- Train task: bouncing task at speed 0.6, target `(98, 50)`, delay 30, no
  obstacles, 800 steps, `kp=1.0`.
- Receiver observation: 31 features from 0196, including report velocity.
- Teacher: scripted `BouncingLeadPolicy`.
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 20 teacher episodes (seeds 31000–31019); 2 DAgger rounds ×20
  (seeds 32000–32019, 33000–33019), all at speed 0.6.
- Evaluation: seeds 110150–110169 at speeds 0.2, 0.4, 0.5, 0.6, 0.8, 1.0;
  teacher, BC, and DAgger.
- Replay: speed 0.6, learned DAgger policy.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher all speeds | teacher ≥0.80 at every speed |
| H2 in-distribution DAgger | speed 0.6 DAgger ≥0.80 |
| H3 cross-speed mean | DAgger mean over non-0.6 speeds ≥0.80 |
| H4 cross-speed every speed | DAgger ≥0.80 at every non-0.6 speed |
| H5 one report | exactly 1 per episode |
| H6 replay/hash | exact at speed 0.6 |
| H7 cost | rows/training seconds reported |

## Freeze rule

- All gates pass: learned receiver generalizes across speeds; no automatic
  benchmark freeze.
- H1 fails: task/teacher regression; stop.
- H2 fails: in-distribution learned receiver breaks; report the negative result.
- H3/H4 fail: cross-speed generalization fails; report the negative result and
  do not tune on test.
- H5–H7 fail: reporting/determinism issue; fix before interpreting.
- Do not tune MLP size, DAgger budget, training speed, eval speeds, observation
  features, controller gains, seeds, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim general speed robustness.
- Add multi-speed training, noise, assignment, or collision here.
- Mix drone and factory scores.
