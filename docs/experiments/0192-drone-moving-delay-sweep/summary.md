# Experiment 0192 — Moving-target delay sweep

- **Status:** complete (null result: delay sweep is flat; no benchmark freeze)
- **Date:** 2026-12-12
- **Type:** world #2 / moving-target delay sensitivity analysis
- **Task:** `world.drone.moving-report.v1`
- **Code:** `src/fabline/harness/drone_moving_delay_sweep.py`
- **CLI:** `python -m fabline drone-moving-delay-sweep`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0078, experiments 0190–0191

## Result in one paragraph

**The delay sweep is flat: exact motion compensation makes the delay
irrelevant.** The lead receiver succeeds **1.00 at delays 0, 15, 30, 45, 60, and
90 steps**, with identical **10.2704 / 926.0 / 0.96** results. The naive receiver
fails **0.00 at every delay**. All six gates pass. This is a null result for
delay sensitivity: the current task tests motion prediction, not delay
robustness. A less predictable target path or a target without a known velocity
is needed to make delay matter. No benchmark freeze.

## Method

- Task config from 0190: target `(62, 50)`, velocity `(0.8, 0)`, 1,200 steps.
- Delays: 0, 15, 30, 45, 60, 90 steps.
- Lead receiver: motion prediction with reflected bounds, velocity feedforward,
  and drag compensation.
- Naive receiver: reported point only.
- Evaluation: seeds 110150–110169, one episode per seed per delay.
- Replay: maximum delay (90) recorded and hashed.

## Formal results

| Delay | Lead success | Lead score | Lead steps | Naive success | Naive score | Naive steps |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.00 | 10.2704 | 926.0 | 0.00 | 0.1652 | 1200.0 |
| 15 | 1.00 | 10.2704 | 926.0 | 0.00 | 0.1652 | 1200.0 |
| 30 | 1.00 | 10.2704 | 926.0 | 0.00 | 0.1652 | 1200.0 |
| 45 | 1.00 | 10.2704 | 926.0 | 0.00 | 0.1652 | 1200.0 |
| 60 | 1.00 | 10.2704 | 926.0 | 0.00 | 0.1652 | 1200.0 |
| 90 | 1.00 | 10.2704 | 926.0 | 0.00 | 0.1652 | 1200.0 |

Replay: seed 110150, delay 90, 926 actions, hash
`5500aafbd2540789e55666748143130b71fbaa28f56370b7673c019155158577`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 lead success at every delay | ≥0.80 all delays | **pass**, 1.00 |
| H2 naive success at every delay | ≤0.20 all delays | **pass**, 0.00 |
| H3 max-delay lead | ≥0.80 at 90 | **pass**, 1.00 |
| H4 one report | exactly 1 per episode | **pass**, 1.0 |
| H5 replay/hash | exact | **pass** |
| H6 cost | delays/seeds/steps/reports reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **The motion model is exact, so delay is fully compensable.** The lead
  predicts the target at the current tick regardless of how old the report is.
- **The task is not a delay-sensitivity test.** It is a moving-target
  prediction test with a delayed message. The 30-step delay is enough to break a
  stale receiver, but not enough to challenge a correct model.
- **The final distance is still 0.96 against a 1.0 radius.** The task is tight
  but deterministic; a different controller gain or path can flip it.
- **A harder variant needs a less predictable path.** A bouncing/turning target,
  an unknown velocity, or a target that reacts would make delay matter.
- **No benchmark freeze.**

## Next

1. A fast-target regime is 0193: lead 1.00→0.45 across delays 0→90, so delay
   matters with a shorter interception budget.
2. A learned receiver at the 60/90-step delays, under a new pre-registration.
3. A bouncing or turning target path, or a learned reporter with a cost.
4. Do not tune velocity, delays, controller gains, radius, seeds, or task on
   test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-report.md`](../../tasks/drone-moving-report.md)
- Raw results: `results/drone-moving-delay-sweep/` (ignored)
