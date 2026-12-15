# Experiment 0202 — Cost-aware report precision

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / cost-aware report-content task audit + learned reporter
- **Task:** `world.drone.report-precision.v1`
- **Code:** `src/fabline/harness/drone_report_precision.py`
- **CLI:** `python -m fabline drone-report-precision`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, RFC 0048, ADR 0079, ADR 0080, experiments 0195–0201

## Question

Can the scout trade report precision against cost? The scout can send a cheap
position-only report (cost 1) or an expensive position+velocity report
(cost 3). Far-start episodes have not bounced yet, so position-only suffices;
near-boundary episodes bounce before reporting, so velocity is required. Does a
learned reporter learn the oracle choice and beat always-state on net score?

## Pilot (disclosed)

Seeds 110150–110169; targets hidden at reset 20/20; far/near starts split 10/10
by seed parity; oracle chooses state iff target vx < 0 at report time:

| Policy | Success | Net score | Report cost |
|---|---:|---:|---:|
| oracle | 1.00 | 8.366 | 2.00 |
| always state | 1.00 | 7.366 | 3.00 |
| always position | 0.50 | 4.363 | 1.00 |

The formal block reuses the seeds and trains a learned reporter on 40 teacher
episodes (seeds 31000–31039).

## Method

- Bouncing task: no obstacles, 800 steps, delay 30, `kp=1.0`, speed 0.6.
- Episode start: near `(98, 50)` for even seeds, far `(60, 50)` for odd seeds.
- Scout index 0 sees the target within 30 and sends one report at first
  visibility.
- Precision choice at send time:
  - `position`: `(x, y, send_tick)`, cost 1.0;
  - `state`: `(x, y, vx, vy, send_tick)`, cost 3.0.
- Blind receiver: `BouncingLeadPolicy` for `state`,
  `BouncingStalePolicy` (initial velocity) for `position`.
- Net score = world score − report cost.
- Reporter observation: 29 features = scout base 8 + 16 rays + target x/y +
  target vx/vy + tick/max_steps.
- Learned reporter: `StandardScaler` + `MLPClassifier(hidden=(64, 64),
  max_iter=300, random_state=0)` cloned from the oracle decision on 40 teacher
  episodes (seeds 31000–31039).
- Baselines: oracle, always-state, always-position, learned reporter.
- Replay: learned reporter episode, seed 110150.

## Gates

| Gate | Threshold |
|---|---|
| H1 oracle success | ≥0.80 |
| H2 always-state success | ≥0.80 |
| H3 always-position fails | ≤0.60 |
| H4 learned success | ≥0.80 |
| H5 learned beats always-state net | learned ≥ always-state +0.50 |
| H6 learned near oracle net | learned ≥ oracle −0.25 |
| H7 one report | exactly 1 per episode for all policies |
| H8 hidden at reset | 100% of episodes |
| H9 replay/hash | exact |
| H10 cost | rows/seconds/costs reported |

## Freeze rule

- All gates pass: valid cost-aware report-precision task and learned reporter;
  no automatic benchmark freeze.
- H1/H2/H3 fail: oracle/baseline task structure changed; stop.
- H4–H6 fail: learned reporter does not learn or save cost; report the negative
  result and do not tune on test.
- H7–H10 fail: reporting/determinism issue; fix before interpreting.
- Do not tune costs, starts, speed, delay, classifier size, teacher episodes,
  observation features, controller gains, seeds, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim general report-cost or precision results.
- Add noise, multi-report protocols, assignment, or collision here.
- Mix drone and factory scores.
