# Experiment 0194 — Learned receiver at long delays

- **Status:** complete (mixed: pre-registered H1 mis-specified and failed; DAgger
  beats the scripted lead at both delays; no benchmark freeze)
- **Date:** 2026-12-14
- **Type:** world #2 / learned receiver on the fast moving-target delay regime
- **Task:** `world.drone.moving-report.v1` (fast regime, delays 60/90)
- **Code:** `src/fabline/harness/drone_moving_delay_bc.py`
- **CLI:** `python -m fabline drone-moving-delay-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0078, experiments 0191–0193

## Result in one paragraph

**Pre-registered H1 failed, but the substantive learned result is positive.**
H1 required teacher success ≥0.80 at delay 60; the actual teacher is 0.60 (the
0.95 reference is delay 30 in 0193). The threshold was mis-specified and is not
changed after the fact. On the intended comparison, DAgger-trained at delay 90
beats the scripted lead at both delays: **0.80 vs 0.60 at delay 60** and **0.50
vs 0.45 at delay 90**. BC is below the lead (0.45 / 0.30), and naive is 0.00.
All other gates pass. A corrected-gate rerun would be a new pre-registration.
No benchmark freeze.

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

## Formal results

| Delay | Policy | Score | Success | Collision | Steps | Final distance |
|---:|---|---:|---:|---:|---:|---:|
| 60 | teacher | 6.2307 | 0.60 | 0.00 | 490.2 | 6.58 |
| 60 | receiver BC | 4.7232 | 0.45 | 0.00 | 517.6 | 7.63 |
| 60 | **receiver DAgger** | **8.2509** | **0.80** | **0.00** | **453.8** | **3.72** |
| 60 | naive | 0.1814 | 0.00 | 0.00 | 600.0 | 13.55 |
| 90 | teacher | 4.7159 | 0.45 | 0.00 | 518.3 | 8.67 |
| 90 | receiver BC | 3.2116 | 0.30 | 0.00 | 546.0 | 9.27 |
| 90 | **receiver DAgger** | **5.2214** | **0.50** | **0.00** | **508.9** | **7.89** |
| 90 | naive | 0.1814 | 0.00 | 0.00 | 600.0 | 13.55 |

Rows: 10,731 teacher / 32,560 after two DAgger rounds. Training and evaluation:
181.7 s. Replay: seed 110150, delay 90, 417 actions, hash
`346197ec83003d042ffcf60c0d52ff67fbbbf9ee6651dcf138b00ac725f4e8f2`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher delay 60 | teacher ≥0.80 | **fail**, 0.60 (mis-specified) |
| H2 teacher delay 90 is hard | teacher ≤0.60 | **pass**, 0.45 |
| H3 learned delay 60 matches | DAgger ≥ teacher60 − 0.20 | **pass**, 0.80 vs 0.60 |
| H4 learned delay 90 matches | DAgger ≥ teacher90 − 0.15 | **pass**, 0.50 vs 0.45 |
| H5 naive | naive ≤0.20 at both delays | **pass**, 0.00 |
| H6 one report | exactly 1 per episode | **pass**, 1.0 |
| H7 replay/hash | exact at delay 90 | **pass** |
| H8 cost | rows/seconds reported | **pass** |

`positive = false` only because of H1; no benchmark freeze.

## Interpretation

- **DAgger beats the scripted lead in the tight regime.** 0.80 vs 0.60 at delay
  60 and 0.50 vs 0.45 at delay 90. The learned policy takes a shorter path
  (453.8 vs 490.2 steps at 60) and finishes closer.
- **BC is weaker than the lead.** 0.45 at delay 60 and 0.30 at delay 90;
  DAgger is essential.
- **Training at one delay transfers to another.** Training at delay 90 and
  evaluating at delay 60 improves over the teacher there too.
- **H1 was mis-specified.** The teacher at delay 60 is 0.60, not 0.80; the 0.95
  reference is delay 30. No gate was lowered after the formal block.
- **One regime, one speed, one controller.** Not a general tracking result.
- **No benchmark freeze.**

## Next

1. A corrected-gate pre-registration is required if a formal positive is needed.
2. A bouncing-target delayed report is 0195: reported velocity matters after
   the turn; lead 1.00 vs stale 0.00/naive 0.00.
3. A learned bouncing receiver, or a learned reporter with cost.
4. Do not tune MLP size, DAgger budget, training delay, speed, horizon, seeds, or
   task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-report.md`](../../tasks/drone-moving-report.md)
- Raw results: `results/drone-moving-delay-bc/` (ignored)
