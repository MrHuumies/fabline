# Experiment 0181 — Two-drone, two-target search

- **Status:** complete (positive multi-agent search task audit; no learned joint
  policy; no benchmark freeze)
- **Date:** 2026-12-08
- **Type:** world #2 / multi-agent partial-observation task audit
- **Task:** `world.drone.multitarget-search.v1`
- **Code:** `src/fabline/harness/drone_multitarget.py`
- **CLI:** `python -m fabline drone-multitarget`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, ADR 0074, experiments 0172–0173

## Result in one paragraph

**The two-drone, two-target search task is valid and cleanly separates the
scripted sweep from hover/random/PD.** The multi-drone sweep reaches **1.00
success / 10.3881 score / 594.0 steps with zero collisions**; hover, random, and
privileged PD fail every seed, and all targets are hidden at reset on **20/20**
episodes. All six gates pass, including exact joint replay hash. This is a task
audit only: there is no learned joint policy and no communication, assignment, or
drone-drone collision mechanic. No benchmark freeze.

## Method

- Two drones; 100×100 plane; dt 0.05; max 2,500 steps.
- Offset-gap wall (x=50, gap center 40, width 12).
- Starts: each drone `x ~ U(35, 45)`, `y ~ U(10, 25)`.
- Targets: `(82, 30)` and `(82, 70)`; target offsets hidden when range >30.
- 16 rays per drone; no drone-drone collision or communication.
- Scripted policy: independent per-drone virtual pass, gap, and vertical sweep;
  switch to the target when visible.
- Success requires both drones within their targets.
- Baselines: hover, seeded random, privileged PD, multi-drone sweep.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: sweep actions on seed 110150 reproduce the joint state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 55.47 |
| random | -0.0235 | 0.00 | 0.85 | 1683.9 | 58.80 |
| PD (privileged) | 0.1284 | 0.00 | 1.00 | 913.0 | 37.32 |
| **multi-drone sweep** | **10.3881** | **1.00** | **0.00** | **594.0** | **0.59** |

Targets hidden at reset: **20/20** episodes.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 sweep success | sweep ≥0.80 | **pass**, 1.00 |
| H2 sweep gap | sweep ≥ random +0.50 | **pass**, +1.00 |
| H3 random not trivial | random ≤0.20 | **pass**, 0.00 |
| H4 all targets hidden at reset | 100% | **pass**, 1.00 |
| H5 replay/hash | exact | **pass** |
| H6 cost | seeds/steps/rays reported | **pass**, 20 seeds / 2,500 steps / 16 rays |

`positive = true`; no benchmark freeze.

## Interpretation

- **Joint success is a real task.** Both drones must find their own hidden
  targets through the shared gap.
- **The scripted policy is independent per drone.** It is not evidence of
  communication, assignment, or collision coordination.
- **The task is a multi-agent scaffold.** A learned joint/centralized policy is
  the next method step.
- **No drone-drone collision.** The world still allows overlap; adding collision
  is a separate mechanic.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. Learned joint/centralized BC or actor-critic on the two-drone task.
2. A shared report/communication channel after the joint baseline.
3. Drone-drone collision or formation mechanics only with a new RFC/ADR.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-multitarget-search.md`](../../tasks/drone-multitarget-search.md)
- Raw results: `results/drone-multitarget/` (ignored)
