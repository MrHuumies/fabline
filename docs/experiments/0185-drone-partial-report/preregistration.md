# Experiment 0185 — Partial-coordinate report task

- **Status:** preregistered
- **Date:** 2026-12-09
- **Type:** world #2 / communication bandwidth task audit
- **Task:** `world.drone.partial-report.v1`
- **Code:** `src/fabline/harness/drone_partial_report.py`
- **CLI:** `python -m fabline drone-partial-report`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0075, ADR 0076, experiments 0183–0184

## Question

When the scout reports only the target x coordinate, can the blind follower
search the y line and reach the target, while the no-report baseline fails?

## Pilot (disclosed)

- Two drones, shared target `(82, 50)`, report range 30, 16 rays each.
- Partial report (target x only): **10.3730 / 1.00 / 1380.4 steps / 0.00
  collisions / 1 report**.
- No report: **0.3264 / 0.00 / 2500.0 steps / final distance 7.07**.
- Hover: 0.00; random: 0.00 with 0.75 collision.
- Targets hidden at reset: **20/20** episodes.
- The formal block reuses the 20 standard seeds and is a deterministic task
  audit, not a generalization estimate.

## Method

- 2 drones; shared target `(82, 50)`; offset-gap wall; 16 rays per drone.
- Scout index 0 sees target within 30; blind index 1 has no target sensor.
- Report payload: **target x only**, one message, no delay/noise.
- Blind local observation: 27 features (own 8 + 16 rays + role/report flags +
  reported x).
- Scripted blind: gap search until past the wall, move to the reported x, then
  sweep y from 0 to 100 with search gain 0.4.
- Baselines: hover, random, no report, partial report.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions + report metadata reproduce the joint state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 report success | report ≥0.80 |
| H2 report gap | report ≥ no-report +0.50 |
| H3 no-report not trivial | no-report ≤0.20 |
| H4 one report | exactly 1 per episode |
| H5 targets hidden at reset | 100% of episodes |
| H6 replay/hash | exact |
| H7 cost | seeds/steps/rays/reports reported |

## Freeze rule

- All gates pass: valid bandwidth-limited communication task; no automatic
  benchmark freeze.
- H1 fails: partial report/search not solvable; revise.
- H2/H3 fail: no-report baseline too strong; the partial report is not needed.
- H4 fails: report count is not one; fix the channel.
- H5 fails: target visible at reset; adjust layout/range.
- H6 fails: determinism/replay issue; stop and fix.
- H7 fails: reporting issue.
- Do not tune report range, axis, search gain, target, starts, wall/gap, rays, or
  seeds on test.

## Do not

- Freeze a drone benchmark.
- Claim general communication or bandwidth-limited protocols.
- Add a learned receiver or learned reporter in this task audit.
- Add delay, noise, or multi-report behavior in this experiment.
