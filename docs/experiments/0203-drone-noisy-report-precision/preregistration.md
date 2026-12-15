# Experiment 0203 — Noisy partial-observation report precision

- **Status:** preregistered
- **Date:** 2026-12-15
- **Type:** world #2 / noisy partial-observation report-precision task + learned cost-aware reporter
- **Task:** `world.drone.noisy-report-precision.v1`
- **Code:** `src/fabline/harness/drone_report_precision_noise.py`
- **CLI:** `python -m fabline drone-noisy-report-precision`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, RFC 0048, ADR 0079, ADR 0080, experiments 0195–0202

## Question

The 0202 learned reporter sees true target velocity and trivially learns the
velocity-sign rule. Does a learned cost-aware reporter still work when the
decision observation is partial and noisy: target position only (no velocity),
bounded position noise, and multiple start positions that split pre- and
post-bounce episodes 50/50? Can it choose position-only (cost 1) versus
state (cost 3) near the oracle net score and beat always-state?

## Pilot (disclosed)

Configuration below, evaluation seeds 110150–110169 (20 episodes; five per
start), training seeds 31000–31039 (40 episodes; ten per start), noise bound
1.0, threshold 0.20:

| Policy | Success | Net score | Cost | State reports |
|---|---:|---:|---:|---:|
| oracle | 1.00 | 8.413 | 2.00 | 0.50 |
| always state | 1.00 | 7.413 | 3.00 | 1.00 |
| always position | 0.50 | 4.408 | 1.00 | 0.00 |
| learned (p ≥ 0.20) | 1.00 | 8.313 | 2.10 | 0.55 |

A threshold check on the same pilot seeds gave learned net 8.313 (0.20–0.30,
success 1.00), 7.912 (0.40–0.50, success 0.95). The pre-registered threshold is
the payoff-derived 0.20: on pre-bounce episodes state wastes 2 cost; on
post-bounce episodes position loses roughly 8 net score, so the approximate
break-even post-bounce probability is 2 / (8 + 2) = 0.20.

## Method

- Bouncing task: no obstacles, 800 steps, delay 30, `kp=1.0`, speed 0.6.
- Starts: target x in `{60, 96, 98, 99}` by `seed % 4`, y=50. Starts 60/96
  report pre-bounce (post-bounce label 0); starts 98/99 report after the bounce
  and require velocity (post-bounce label 1).
- Scout index 0 sees the target within 30 and sends one report at first
  visibility.
- Precision choice at send time, made from the reporter's noisy partial view:
  - `position`: `(x, y, send_tick)`, cost 1.0;
  - `state`: `(x, y, vx, vy, send_tick)`, cost 3.0.
- The selected precision payload is generated from canonical target state at
  send time; sensing noise affects the reporter's decision observation only.
- Blind receiver: lead for `state`, stale (initial velocity) for `position`.
- Net score = world score − report cost.
- Reporter observation (25 features): scout own 6 features (x, y, vx, vy,
  battery, alive; target-relative world features omitted), 16 rays, noisy
  target x/y normalized by width/height, tick/max_steps.
- Noise: per-episode deterministic uniform `[-1.0, 1.0]` on target x and y
  from `numpy.random.default_rng([seed, 9203])`.
- Learned reporter: `StandardScaler` + `MLPClassifier(hidden=(64, 64),
  max_iter=300, random_state=0)` fit on oracle post-bounce labels from 40
  teacher episodes (seeds 31000–31039). Action is `state` iff predicted
  post-bounce probability ≥ 0.20; otherwise `position`.
- Baselines: oracle (state iff true vx < 0), always-state, always-position,
  learned reporter.
- Replay: learned reporter episode, seed 110150.

## Gates

| Gate | Threshold |
|---|---|
| H1 oracle success | ≥0.80 |
| H2 always-state success | ≥0.80 |
| H3 always-position fails | ≤0.60 |
| H4 learned success | ≥0.90 |
| H5 learned beats always-state net | learned ≥ always-state +0.50 |
| H6 learned near oracle net | learned ≥ oracle −0.30 |
| H7 one report | exactly 1 per episode for all policies |
| H8 hidden at reset | 100% of episodes |
| H9 replay/hash | exact |
| H10 cost | rows/seconds/costs reported |

## Freeze rule

- All gates pass: valid noisy cost-aware reporter task and learned reporter;
  no automatic benchmark freeze.
- H1/H2/H3 fail: oracle/baseline task structure changed; stop.
- H4–H6 fail: learned reporter does not save cost or generalize under noise;
  report the negative result and do not tune on test.
- H7–H10 fail: reporting/determinism issue; fix before interpreting.
- Do not tune noise bound, starts, threshold, costs, speed, delay, classifier
  size, teacher episodes, observation features, controller gains, seeds, or
  task on test.

## Do not

- Freeze a drone benchmark.
- Claim general noisy-report or cost results.
- Add multi-report protocols, assignment, or collision here.
- Mix drone and factory scores.
