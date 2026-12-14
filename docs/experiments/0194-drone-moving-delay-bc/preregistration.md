# Experiment 0194 — Learned receiver at long delays

- **Status:** preregistered
- **Date:** 2026-12-14
- **Type:** world #2 / learned receiver on the fast moving-target delay regime
- **Task:** `world.drone.moving-report.v1` (fast regime, delays 60/90)
- **Code:** `src/fabline/harness/drone_moving_delay_bc.py`
- **CLI:** `python -m fabline drone-moving-delay-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0078, experiments 0191–0193

## Question

Can a learned receiver match the scripted lead when the delay consumes the
interception budget? The fast regime at velocity 1.8 and 600 steps gives lead
success 0.60 at delay 60 and 0.45 at delay 90 (0193). This experiment trains at
delay 90 and evaluates at delays 60 and 90.

## Pilot (disclosed)

With 10 teacher episodes at delay 90, 2 DAgger rounds ×10, MLP 2×64, 300
iterations, and pilot seeds 120150–120169:

| Policy | Delay 60 | Delay 90 |
|---|---:|---:|
| DAgger round 0 | 0.90 | 0.50 |
| DAgger round 1 | 0.70 | 0.40 |

The pilot did not beat the scripted lead; it mostly matched it. The formal block
uses 20 teacher episodes and the standard seeds.

## Method

- Fast regime: target `(62, 50)`, velocity `(1.8, 0)`, `max_steps=600`.
- Train at report delay 90; evaluate at delays 60 and 90.
- Receiver observation: 31 features from 0191 (own state + 16 rays + report
  flag/position + elapsed/max_steps + target velocity).
- Teacher: scripted `LeadReportPolicy` with reflected prediction, velocity
  feedforward, and drag compensation.
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 20 teacher episodes (seeds 31000–31019); 2 DAgger rounds ×20
  (seeds 32000–32019, 33000–33019), all at delay 90.
- Evaluation: seeds 110150–110169 at delays 60 and 90; teacher, BC, DAgger, and
  naive baselines.
- Replay: delay 90, learned DAgger policy, actions + report metadata.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher delay 60 | teacher ≥0.80 |
| H2 teacher delay 90 is hard | teacher ≤0.60 |
| H3 learned delay 60 matches | DAgger ≥ teacher60 − 0.20 |
| H4 learned delay 90 matches | DAgger ≥ teacher90 − 0.15 |
| H5 naive | naive ≤0.20 at both delays |
| H6 one report | exactly 1 per episode per delay |
| H7 replay/hash | exact at delay 90 |
| H8 cost | rows/training seconds reported |

## Freeze rule

- All gates pass: learned long-delay baseline matches the scripted lead; no
  automatic benchmark freeze.
- H1/H2 fail: the fast-regime reference changed; stop.
- H3/H4 fail: learned receiver does not match the lead; report the negative
  result and do not tune on test.
- H5 fails: naive baseline too strong.
- H6–H8 fail: reporting/determinism issue; fix before interpreting.
- Do not tune MLP size, DAgger budget, training delay, speed, horizon, seeds, or
  task on test.

## Post-run note

H1 as written (teacher delay 60 ≥0.80) failed: the actual teacher is 0.60. The
0.95 reference in 0193 is delay 30, not delay 60; the H1 threshold was
mis-specified. The gate is not changed after the formal block. DAgger beats the
teacher at both delays (0.80 vs 0.60 at 60; 0.50 vs 0.45 at 90), and all other
gates pass. A corrected-gate rerun would be a new pre-registration.

## Do not

- Freeze a drone benchmark.
- Claim a win over the scripted lead; this is a match test.
- Add a new target path, reporter, assignment, or collision here.
- Mix drone and factory scores.
