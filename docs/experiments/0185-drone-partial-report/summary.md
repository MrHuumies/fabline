# Experiment 0185 — Partial-coordinate report task

- **Status:** complete (positive bandwidth-limited communication task audit; no
  learned receiver/reporter; no benchmark freeze)
- **Date:** 2026-12-09
- **Type:** world #2 / communication bandwidth task audit
- **Task:** `world.drone.partial-report.v1`
- **Code:** `src/fabline/harness/drone_partial_report.py`
- **CLI:** `python -m fabline drone-partial-report`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0075, ADR 0076, experiments 0183–0184

## Result in one paragraph

**A single scalar report is enough if the receiver searches the missing
coordinate.** The scout sends only the target **x**; the blind follower searches
the y line and reaches **1.00 success / 10.3730 score / 1380.4 steps with one
report**. Without the report, the follower fails (**0.00 / 0.3264 / 2500.0**).
Hover and random fail every seed. All seven gates pass, including exact replay.
This is one scalar on one axis, one target, one layout, not a general bandwidth
model. No benchmark freeze.

## Method

- 2 drones; shared target `(82, 50)`; offset-gap wall; 16 rays each.
- Scout index 0 sees target within 30; blind index 1 has no target sensor.
- Report payload: target **x only**, one message, no delay/noise.
- Blind observation: 27 features (own 8 + 16 rays + role/report flags + reported
  x).
- Scripted blind: gap search until past the wall, move to the reported x, then
  sweep y from 0 to 100 with search gain 0.4.
- Baselines: hover, random, no report, partial report.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions and report metadata reproduce the joint state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 53.23 | 0.0 |
| random | -0.1343 | 0.00 | 0.75 | 2141.0 | 72.23 | 0.0 |
| no report | 0.3264 | 0.00 | 0.00 | 2500.0 | 7.07 | 0.0 |
| **partial report** | **10.3730** | **1.00** | **0.00** | **1380.4** | **0.49** | **1.0** |

Targets hidden at reset: **20/20** episodes.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 report success | report ≥0.80 | **pass**, 1.00 |
| H2 report gap | report ≥ no-report +0.50 | **pass**, +1.00 |
| H3 no-report not trivial | no-report ≤0.20 | **pass**, 0.00 |
| H4 one report | exactly 1 per episode | **pass**, 1.00 |
| H5 targets hidden at reset | 100% | **pass**, 1.00 |
| H6 replay/hash | exact | **pass** |
| H7 cost | seeds/steps/rays/reports reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **A partial message can still solve the task.** The blind uses the reported x
  and searches y; the no-report baseline fails.
- **The receiver now has a real search problem.** This is not one-step homing;
  it must sweep the missing coordinate.
- **The scripted search is fixed and slow.** A learned receiver is open.
- **One scalar, one axis, one target.** Not a general bandwidth-limited
  protocol.
- **No benchmark freeze.**

## Next

1. Learned receiver for the partial-coordinate report is 0186: BC 0.00 →
   DAgger 1.00.
2. Noisy partial report is 0187: bounded x-noise; band 1.00 vs single 0.65.
3. Multi-report or broadcast protocol only with a new RFC.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-partial-report.md`](../../tasks/drone-partial-report.md)
- Raw results: `results/drone-partial-report/` (ignored)
