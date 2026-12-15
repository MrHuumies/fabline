# Experiment 0202 — Cost-aware report precision

- **Status:** complete (positive cost-aware task + learned reporter; all gates
  pass; no benchmark freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / cost-aware report-content task audit + learned reporter
- **Task:** `world.drone.report-precision.v1`
- **Code:** `src/fabline/harness/drone_report_precision.py`
- **CLI:** `python -m fabline drone-report-precision`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, RFC 0048, ADR 0079, ADR 0080, experiments 0195–0201

## Result in one paragraph

**The learned reporter matches the oracle precision choice and saves cost.** On
seeds 110150–110169 (10 near-boundary, 10 far-start; targets hidden at reset
20/20), the learned reporter chooses position-only for far reports and
position+velocity for post-bounce reports, reaching **1.00 success / 8.3665 net
score / 2.00 cost**. The oracle is identical; always-state is 1.00 / 7.3665 /
3.00; always-position is 0.50 / 4.3631 / 1.00. All ten gates pass, including a
clear +1.0 net-score gain over always-state and exact replay. No benchmark
freeze.

## Method

- Bouncing task: no obstacles, 800 steps, delay 30, `kp=1.0`, speed 0.6.
- Episode start: near `(98, 50)` for even seeds, far `(60, 50)` for odd seeds.
- Scout sends one report at first visibility; choice at send time:
  - `position`: `(x, y, send_tick)`, cost 1.0;
  - `state`: `(x, y, vx, vy, send_tick)`, cost 3.0.
- Blind receiver: lead for `state`, stale (initial velocity) for `position`.
- Net score = world score − report cost.
- Reporter observation: 29 features = scout base 8 + 16 rays + target x/y +
  target vx/vy + tick/max_steps.
- Learned reporter: `StandardScaler` + `MLPClassifier(hidden=(64, 64),
  max_iter=300, random_state=0)` cloned from oracle labels on 40 teacher episodes
  (seeds 31000–31039; 20 state, 20 position).
- Baselines: oracle, always-state, always-position, learned reporter.
- Replay: learned reporter episode, seed 110150.

## Formal results

| Policy | Net score | Success | Cost | State reports | Steps |
|---|---:|---:|---:|---:|---:|
| oracle | 8.3665 | 1.00 | 2.00 | 0.50 | 358.9 |
| always-state | 7.3665 | 1.00 | 3.00 | 1.00 | 358.9 |
| always-position | 4.3631 | 0.50 | 1.00 | 0.00 | 581.0 |
| **learned** | **8.3665** | **1.00** | **2.00** | **0.50** | **358.9** |

Rows: 40 teacher samples (20 state labels, 20 position labels); 5.0 s. Replay:
seed 110150, 348 actions, hash
`6fcd095422d0f1c477815942bb73087b932ca780d87bda40d48bc0f68267221f`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 oracle success | ≥0.80 | **pass**, 1.00 |
| H2 always-state success | ≥0.80 | **pass**, 1.00 |
| H3 always-position fails | ≤0.60 | **pass**, 0.50 |
| H4 learned success | ≥0.80 | **pass**, 1.00 |
| H5 learned beats always-state net | ≥ +0.50 | **pass**, +1.00 |
| H6 learned near oracle net | ≥ oracle −0.25 | **pass**, 0.00 gap |
| H7 one report | exactly 1 per episode | **pass** |
| H8 hidden at reset | 100% | **pass**, 20/20 |
| H9 replay/hash | exact | **pass** |
| H10 cost | rows/seconds/costs reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **What to send matters, not just whether to send.** Position-only is enough for
  far pre-bounce reports and fails near the boundary; state is required after the
  bounce.
- **The learned reporter saves 1.0 net score over always-state** by choosing the
  cheap report exactly when it is sufficient.
- **Always-position fails near-boundary episodes** (0.50 overall success);
  precision is not optional.
- **The 0.50 state-report rate matches the 10/10 near/far split.** The reporter
  learns the oracle rule; this is a baseline, not a challenge.
- **One start pair, one speed, one delay, one cost pair.** Not a general
  report-cost model.
- **No benchmark freeze.**

## Next

1. Noisy partial-observation report precision is 0203: learned net 8.3126 vs
   always-state 7.4126 vs oracle 8.4126; all gates pass.
2. A noise sweep or report-cost vs precision tradeoff sweep.
3. A phase-aware observation or turning-point sweep.
4. Do not tune costs, starts, speed, delay, classifier size, teacher episodes,
   observation features, controller gains, seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-report-precision.md`](../../tasks/drone-report-precision.md)
- Raw results: `results/drone-report-precision/` (ignored)
