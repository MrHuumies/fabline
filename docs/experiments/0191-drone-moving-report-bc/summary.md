# Experiment 0191 — Learned moving-target receiver

- **Status:** complete (positive learned receiver; BC saturates; no benchmark
  freeze)
- **Date:** 2026-12-12
- **Type:** world #2 / learned receiver on a moving-target delayed report
- **Task:** `world.drone.moving-report.v1`
- **Code:** `src/fabline/harness/drone_moving_report_bc.py`
- **CLI:** `python -m fabline drone-moving-report-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0078, experiments 0190–0191

## Result in one paragraph

**The moving-target report is easy for a feed-forward receiver.** BC reaches
**1.00 success / 10.2704 / 926.0 steps / 0.96 final distance**, essentially
matching the scripted teacher; two DAgger rounds add nothing. The 31-feature
observation includes the report, elapsed time, known target velocity, own state,
and 16 local rays, so the policy can reproduce the lead controller. All seven
gates pass, including exact replay and one report. This is a positive learned
baseline, not a challenge: BC saturates. No benchmark freeze.

## Method

- 2 drones; shared target starts `(62, 50)`, velocity `(0.8, 0)`, reflecting at
  bounds; report delayed 30 steps.
- Receiver observation: 31 features = own 8 with target offsets zeroed + 16
  rays + role/report flag + report position + elapsed/max_steps + target
  velocity.
- Teacher: scripted `LeadReportPolicy` with motion prediction, velocity
  feedforward, and drag compensation.
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 20 teacher episodes (seeds 31000–31019); 2 DAgger rounds ×20
  (seeds 32000–32019, 33000–33019).
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions + report metadata reproduce the joint state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| teacher | 10.2704 | 1.00 | 0.00 | 926.0 | 0.96 | 1.0 |
| receiver BC | 10.2704 | 1.00 | 0.00 | 926.0 | 0.96 | 1.0 |
| receiver DAgger | 10.2704 | 1.00 | 0.00 | 926.0 | 0.96 | 1.0 |

Rows: 18,520 teacher / 55,560 after two DAgger rounds. Training and evaluation:
186.1 s. Replay: seed 110150, 926 actions, hash
`3afe387c0570e9c9e3f333ecabc67f3bf6bf16fc9938635e6eac0b0d70e78a06`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 BC success | BC ≥0.80 | **pass**, 1.00 |
| H3 DAgger success | DAgger ≥0.80 | **pass**, 1.00 |
| H4 near teacher score | DAgger ≥0.90 × teacher | **pass**, 1.00× |
| H5 one report | exactly 1 per episode | **pass**, 1.0 |
| H6 replay/hash | exact | **pass** |
| H7 cost | rows/seconds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **The observation contract is sufficient.** Report position, elapsed time,
  and known velocity give the policy everything the lead controller uses.
- **BC saturates.** DAgger adds no measurable gain; the line is a positive
  baseline, not a challenge.
- **The task remains tight.** Final distance 0.96 against radius 1.0; a
  different controller gain or target path can flip it.
- **This is one linear path, one velocity, one delay.** It is not a general
  tracking or delay result.
- **No benchmark freeze.**

## Next

1. Delay sweep is 0192: lead 1.00 and naive 0.00 at delays 0–90; flat, so the
   task tests motion prediction, not delay sensitivity.
2. A bouncing/turning target path, under a new pre-registration.
3. Learned reporter with a cost.
4. A learned receiver without the target-velocity feature, only with history.
4. Do not tune MLP size, DAgger budget, observation features, target path,
   velocity, delay, seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-report.md`](../../tasks/drone-moving-report.md)
- Raw results: `results/drone-moving-report-bc/` (ignored)
