# Experiment 0173 — Randomized-target search task

- **Status:** complete (positive partial-observation search task audit; no
  benchmark freeze)
- **Date:** 2026-12-05
- **Type:** world #2 / partial-observation search task audit
- **Task:** `world.drone.random-search.v1`
- **Code:** `src/fabline/harness/drone_random_search.py`
- **CLI:** `python -m fabline drone-random-search`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0070, ADR 0071, experiment 0172

## Result in one paragraph

**Randomizing the target turns fixed-target search into a real sweep problem,
and the observation-limited sweep policy solves it.** The sweep reaches **1.00
success / 10.3918 score / 483.8 steps with zero collisions**; random and hover
fail every seed, and privileged PD reaches only 0.05 because it flies into the
wall. The target is hidden at reset on **20/20** seeds. All six gates pass,
including exact replay hash. The BC/DAgger method result is separate (0174).
No benchmark freeze.

## Method

- Offset-gap wall; target x=82, target y ~ U(20,80); target hidden beyond 30.
- Search policy: virtual target `(100,40)` until past the wall, then `(72,40)`,
  then a vertical sweep between y=15 and y=85; switch to target when visible.
- Baselines: hover, seeded random, privileged PD, sweep search.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: sweep actions on seed 110150 with the random-target layout reproduce
  the final state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 56.40 |
| random | 0.0047 | 0.00 | 0.85 | 1290.5 | 55.74 |
| PD (privileged) | 0.5805 | 0.05 | 0.95 | 71.8 | 45.01 |
| **sweep** | **10.3918** | **1.00** | **0.00** | **483.8** | **1.00** |

Target hidden at reset: **20/20** seeds.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 sweep success | sweep ≥0.80 | **pass**, 1.00 |
| H2 sweep gap | sweep ≥ random +0.50 | **pass**, +1.00 |
| H3 random not trivial | random ≤0.20 | **pass**, 0.00 |
| H4 target hidden at reset | 100% | **pass**, 1.00 |
| H5 replay/hash | exact | **pass** |
| H6 cost | seeds/steps/rays reported | **pass**, 20 seeds / 2,500 steps / 16 rays |

`positive = true`; no benchmark freeze.

## Interpretation

- **Random target position makes search the task.** A fixed virtual point is no
  longer sufficient; the policy must sweep the target region.
- **The sweep is observation-limited.** The target offset is zero until the
  beacon range is reached.
- **Privileged PD is only a comparison.** It sees the target globally and still
  performs poorly because it ignores the wall.
- **The task is one fixed layout and one beacon range.** It is not a general
  search benchmark.
- **No benchmark freeze.** The learned method result is 0174.

## Next

1. Learned method: BC 0.05 → DAgger 1.00 (0174).
2. Frame-stack BC is 0.50 (0175); a 12-step GRU reaches 0.70 BC with 20 teacher
   episodes (0176).
3. A true online recurrent policy and robustness/OOD are next.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-random-search.md`](../../tasks/drone-random-search.md)
- Raw results: `results/drone-random-search/` (ignored)
