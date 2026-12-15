# Experiment 0197 — Bouncing-target speed sweep

- **Status:** complete (positive boundary characterization; no benchmark freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / bouncing-target speed boundary analysis
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_speed_sweep.py`
- **CLI:** `python -m fabline drone-bouncing-speed-sweep`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0079, experiments 0195–0196

## Result in one paragraph

**The reported velocity becomes necessary above target speed 0.5.** Lead
succeeds **1.00 at every speed** from 0.2 to 1.0. Stale (initial velocity)
succeeds at 0.2/0.4 (**1.00**), drops to **0.35** at 0.5, and fails **0.00** at
0.6, 0.8, and 1.0. Naive succeeds at 0.2 (**0.95**) but fails **0.00** from 0.4
up. No-report is 0.00 except an accidental **0.35** at 0.8. All nine gates pass.
This is a speed-boundary characterization for one start, delay, and controller.
No benchmark freeze.

## Method

- Bouncing task config: target `(98, 50)`, no obstacles, 800 steps, report delay
  30, `kp=1.0`.
- Target initial velocity `(speed, 0)` for speeds 0.2, 0.4, 0.5, 0.6, 0.8, 1.0.
- Lead uses reported velocity; stale uses initial velocity; naive uses the
  reported point; no-report searches without a report.
- Evaluation: seeds 110150–110169, one episode per seed per speed.
- Replay: maximum speed 1.0 recorded and hashed.

## Formal results

| Speed | Lead | Stale | Naive | No report |
|---:|---:|---:|---:|---:|
| 0.2 | 1.00 | 1.00 | 0.95 | 0.00 |
| 0.4 | 1.00 | 1.00 | 0.00 | 0.00 |
| 0.5 | 1.00 | 0.35 | 0.00 | 0.00 |
| 0.6 | 1.00 | 0.00 | 0.00 | 0.00 |
| 0.8 | 1.00 | 0.00 | 0.00 | 0.35 |
| 1.0 | 1.00 | 0.00 | 0.00 | 0.00 |

Replay: seed 110150, speed 1.0, 401 actions, hash
`15815c14efd812d9ef892d3c32e59db7c60ea27d2a19db6339fd7d435c35744a`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 lead at all speeds | ≥0.80 all | **pass**, 1.00 |
| H2 slow stale works | ≥0.80 at 0.2/0.4 | **pass**, 1.00 |
| H3 fast stale fails | ≤0.20 at 0.6/0.8/1.0 | **pass**, 0.00 |
| H4 fast velocity gap | lead ≥ stale +0.50 at 0.6 | **pass**, +1.00 |
| H5 slow naive works | ≥0.80 at 0.2 | **pass**, 0.95 |
| H6 fast naive fails | ≤0.20 at 0.6/0.8/1.0 | **pass**, 0.00 |
| H7 one report | 1 per reported episode | **pass** |
| H8 replay/hash | exact at speed 1.0 | **pass** |
| H9 cost | speeds/seeds/steps/reports reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **The velocity report is optional at very low speed and necessary at 0.6+.**
  Below 0.5 the stale-velocity receiver can still recover; at 0.6+ it trails and
  fails.
- **Naive only works at speed 0.2.** At 0.4+ going to the reported point is not
  enough, even though the target moves slowly.
- **Lead is robust across the sweep.** 1.00 at every speed; steps rise from 272.2
  at 0.2 to 428.9 at 1.0.
- **No-report at speed 0.8 is an accidental 0.35.** A fast bouncing target can
  cross the sweeping blind; this is not a communication success.
- **One start, one delay, one controller.** Not a general speed/turning-point
  result.
- **No benchmark freeze.**

## Next

1. Cross-speed learned receiver is 0198: trained at 0.6, in-distribution 1.00,
   cross-speed mean 0.01; negative.
2. Multi-speed training, under a new pre-registration.
3. A delay × speed grid, or a learned reporter with a report cost.
4. Do not tune speeds, start, delay, controller gains, radius, seeds, or task on
   test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-bouncing-report.md`](../../tasks/drone-bouncing-report.md)
- Raw results: `results/drone-bouncing-speed-sweep/` (ignored)
