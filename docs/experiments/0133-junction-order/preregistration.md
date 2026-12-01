# Experiment 0133 — Build-order-aware junction control audit

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** world task / build-order control baseline
- **Task:** `factory.junction.order.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/junction_order_audit.py`
- **CLI:** `python -m fabline junction-order-audit`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0042, ADR 0056, experiments 0131–0132

## Question

Does making the world tick between builds create a meaningful order-dependent
control task? The 0131 env built everything at tick 0 and random best-of-N found
the 36 ceiling. Here each build advances 10 ticks, so early builds can produce
and late builds lose production time.

## Method

- Same fixed downstream, 13 build sites, 24 build actions + commit, 39-float
  observation, entity budget 16, max 12 builds.
- `build_interval = 10`: after each build, run 10 ticks; commit runs the
  remaining ticks to 500.
- Scripted assignments:
  - split+merge built in flow order (source to sink);
  - split+merge in reverse order;
  - split+merge interleaved (build both branches early);
  - linear flow;
  - merge-miners flow.
- Random valid policy: 50 episodes, seed 0, same interval.
- Default parity: `build_interval = 0` must still give split 36 and linear 26.

## Pilot (design check)

| Policy | Reward | Blocked |
|---|---:|---:|
| split flow | 31 | 2975 |
| split reverse | 28 | 1975 |
| split interleave | 31 | 3275 |
| linear flow | 25 | 779 |
| merge flow | 23 | 2972 |
| random mean | 9.04 | — |

Random max 29, 22/50 nonzero. Flow/interleave beat reverse by 3 gears; random
max is below the flow ceiling.

## Gates

| Gate | Threshold |
|---|---|
| H1 default parity | interval-0 split = 36, linear = 26 |
| H2 order effect | flow reward > reverse reward |
| H3 flow vs random | flow reward > random mean |
| H4 random ceiling gap | random max < flow reward |
| H5 flow vs linear | flow reward > linear reward |
| H6 determinism | same policy twice gives the same hash/reward |
| H7 reported | policies, orders, rewards, and blocking reported |

## Freeze rule

- All gates pass: report a positive order-aware control baseline. Do not freeze
  a benchmark; the order effect is modest and the site scaffold is fixed.
- H2 fails: order does not matter; the task is not discriminative; close it.
- H3/H4 fail: random still reaches the ceiling; close or redesign.
- H5 fails: the split assignment does not beat linear under ticking.
- H1/H6 fail: env regression; fix it.

## Analysis

- Report flow/reverse/interleave/linear/merge rewards and blocked ticks.
- Report the random mean/max/nonzero.
- Compare the order effect with the 0131 interval-0 env.
- Positive/negative results go first.
- This is a task audit, not a learned policy.

## Do not

- Tune `build_interval`, sites, or budget to enlarge the order effect.
- Train a policy in this experiment.
- Freeze a benchmark on the fixed scaffold.
- Retune 0124–0132.
