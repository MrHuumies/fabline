# Experiment 0183 — One-shot scout/follower report task

- **Status:** preregistered
- **Date:** 2026-12-09
- **Type:** world #2 / communication task audit
- **Task:** `world.drone.scout-report.v1`
- **Code:** `src/fabline/harness/drone_report.py`
- **CLI:** `python -m fabline drone-report`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0075, RFC 0046, ADR 0074

## Question

Can a single deterministic report from a scout to a blind follower make a
two-drone shared-target task solvable, while the same follower fails without the
report?

## Pilot (disclosed)

- Two drones, one shared target `(82, 50)`, report range 30, 16 rays each.
- Scout report: **10.3700 / 1.00 / 448.6 steps / 0.00 collisions / 1 report**.
- No report: **0.3073 / 0.00 / 2500.0 steps**.
- Hover: 0.00; random: 0.00 with 0.75 collision.
- Targets hidden at reset: **20/20** episodes.
- The formal block reuses the 20 standard seeds and is a deterministic task
  audit, not a generalization estimate.

## Method

- 2 drones; 100×100 plane; dt 0.05; max 2,500 steps.
- Shared target `(82, 50)`; offset-gap wall; 16 rays per drone.
- Scout index 0 sees target within 30; blind index 1 has no target sensor.
- Per-drone observation: 28 features (own 8 + 16 rays + role/report flags +
  report offset).
- Report: one message, target position, no delay/noise, sent on first visibility.
- Scripted scout: single-drone sweep; scripted blind: gap search until report,
  then target attraction.
- Baselines: hover, random, scout without report, scout with report.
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

- All gates pass: valid communication task; no automatic benchmark freeze.
- H1 fails: report policy not solvable; revise.
- H2/H3 fail: no-report baseline is too strong; the report is not necessary.
- H4 fails: report count is not one; fix the channel.
- H5 fails: target visible at reset; adjust layout/range.
- H6 fails: determinism/replay issue; stop and fix.
- H7 fails: reporting issue.
- Do not tune report range, target, starts, wall/gap, rays, gains, or seeds on
  test.

## Do not

- Freeze a drone benchmark.
- Claim general communication or emergent language.
- Add a learned reporter/receiver in this task audit.
- Add delay, noise, bandwidth, or packet loss in this experiment.
