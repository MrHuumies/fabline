# Experiment 0172 — Target-search drone task

- **Status:** complete (positive partial-observation task audit; disclosed BC
  pilot not promoted; no benchmark freeze)
- **Date:** 2026-12-04
- **Type:** world #2 / partial-observation task audit
- **Task:** `world.drone.target-search.v1`
- **Code:** `src/fabline/harness/drone_search.py`
- **CLI:** `python -m fabline drone-search`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0069, ADR 0070, experiments 0170–0171

## Result in one paragraph

**The target offset is now genuinely hidden until the drone finds it.** The
observation-limited search policy reaches **1.00 success / 10.3715 score /
414.1 steps with zero collisions**; hover and random fail every seed, and
privileged PD sees the global target but reaches only 0.15. The target is hidden
at reset on **20/20** seeds. All six gates pass, including exact replay hash. A
disclosed BC pilot saturates with full data (1.00) and reaches 0.70 with five
episodes; DAgger recovers 1.00, but it was **not promoted** as a separate method
experiment. No benchmark freeze.

## Method

- Task: offset-gap wall; target offset zeroed when target range >30.
- Observation: 28 features; target-offset features are zero when hidden.
- Search policy: target attraction when visible; otherwise virtual target
  `(100, 50)`; ray repulsion strength 4.0.
- Baselines: hover, seeded random, privileged PD with global target,
  observation-limited search.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: search actions on seed 110150 with the target-search layout reproduce
  the final state hash.

## Pilot (disclosed)

- Search policy: 10.3715 / 1.00 / 414.1 / 0.00 collisions.
- Privileged PD: 1.6105 / 0.15; random 0.00; hover 0.00.
- Target hidden at reset: 20/20.
- BC pilot: 100 teacher episodes saturate at 1.00 / 10.3715 / 520.2. A
  5-episode pilot is 0.70 / 7.3315 / 1018.6; two DAgger rounds ×5 recover
  1.00 / 10.3715. This overlaps the data-efficiency result in 0171, so it was
  not promoted.
- The formal task block reuses the 20 standard seeds and is a deterministic task
  audit, not a generalization estimate.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 53.54 |
| random | 0.0052 | 0.00 | 0.85 | 1290.5 | 52.80 |
| PD (privileged) | 1.6105 | 0.15 | 0.85 | 104.3 | 37.91 |
| **search** | **10.3715** | **1.00** | **0.00** | **414.1** | **1.00** |

Target hidden at reset: **20/20** seeds.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 search success | search ≥0.80 | **pass**, 1.00 |
| H2 search gap | search ≥ random +0.50 | **pass**, +1.00 |
| H3 random not trivial | random ≤0.20 | **pass**, 0.00 |
| H4 target hidden at reset | 100% | **pass**, 1.00 |
| H5 replay/hash | exact | **pass** |
| H6 cost | seeds/steps/rays reported | **pass**, 20 seeds / 2,500 steps / 16 rays |

`positive = true`; no benchmark freeze.

## Interpretation

- **This is a genuine partial-observation step.** The target offset is zero at
  reset and only appears within the beacon range.
- **A local search policy solves it without global target information.** It
  searches toward a fixed virtual point, follows the wall, then switches to the
  target.
- **Privileged PD is not an observation-limited baseline.** It is a comparison
  only; it still sees the target globally.
- **Full-data BC saturates.** The 5-episode pilot is weak and DAgger recovers,
  but that result overlaps 0171. The target-search task itself is a spatial/
  partial-observation diagnostic, not a new method challenge.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. Randomized-target search is 0173: sweep 1.00/10.3918, hidden at reset 20/20;
   BC 0.05 → DAgger 1.00 (0174).
2. A frame-stack/recurrent or robustness/OOD variant next.
3. Multi-drone coverage/communication later.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-target-search.md`](../../tasks/drone-target-search.md)
- Raw results: `results/drone-search/` (ignored)
