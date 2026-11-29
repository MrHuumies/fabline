# ADR 0048 — Dynamic order arrivals task

- **Status:** accepted; standard `factory-v0.12` frozen
- **Date:** 2026-11-29
- **Related:** RFC 0034, experiment 0107,
  [order-control task](../tasks/order-control.md),
  [`factory-v0.3`](../../benchmarks/factory-v0.3/card.md)
- **Predecessor:** `factory-v0.11` is frozen and immutable; `factory-v0.12`
  is the next demand-arrival version

## Context

The order-control task (0090) and order planning (0091) are positive, but all
orders are known at reset. That measures allocation and scheduling, not demand
arrival. The coverage review lists dynamic demand/order arrivals as an open
axis. The existing `Order` record has no arrival time and the order-control
environment reveals the whole queue immediately.

The pilot (0107) tested an opt-in arrival layer with a noisy next-order
forecast. At success value 250 the schedule oracle itself failed the 0.60
success gate, so the target was not attainable. At 230 the pilot gives:

- best fixed 188.6 / 0.20;
- EDF 239.8 / 0.40; forecast-aware 259.2 / 0.60; random 244.8 / 0.40;
- schedule-aware oracle 275.2 / 0.80;
- tabular Q 265.0 / 0.80.

The pilot block is 300–304 for evaluation and 400–499 for Q training. The formal
block is fresh.

## Decision

Add an **opt-in** task layer, `factory.orders.arrival.v1`:

- five orders arriving over the episode with jitter;
- task-layer inventory and a noisy next-order forecast;
- gear/component recipe action only;
- success at fulfilled value 230;
- fixed, scripted, oracle, random, and tabular-Q baselines;
- gates H1–H6 as in RFC 0034.

The default `FactoryWorld`, canonical state, and frozen benchmark hashes are
unchanged. `Order` gains a default `arrival=0` field for the task layer; the
frozen order-control task is not changed.

## Formal result

The formal block (seeds 700–709, Q train 800–899) passes all six gates:
tabular Q **271.1 / 0.70** vs best fixed **226.2 / 0.60** and oracle
**316.2 / 0.90**; forecast-aware is **281.7 / 0.80**. Q trails forecast-aware
by 10.6 and is reported honestly. Frozen as standard because the registered
gates pass, not because Q is the strongest policy.

## Consequences

- The project gains an arrival/demand-signal axis without new world physics.
- The forecast is deliberately noisy (0.7); this is a chosen regime, not a
  tuned result.
- The task is **standard**: the formal H1–H6 gates pass. Q is not the strongest
  policy; the gate comparison is against the best fixed baseline.
- The formal block was reviewed and frozen as `factory-v0.12`; package release
  0.13.0.

## Alternatives

- **Add arrivals to order control.** Rejected: it would change a positive,
  existing task and its expected behavior.
- **Use a deterministic forecast.** Rejected: it makes pre-production trivial
  and removes the demand-signal decision.
- **Keep success at 250.** Rejected after the pilot: the schedule oracle only
  reached 0.40, so the gate was not attainable.
- **Lower the success gate to 0.40.** Rejected: do not lower gates to make a
  learned baseline win.

## Follow-ups

- [ ] Formal 0107 on fresh seeds.
- [ ] If standard, decide whether a `factory-v0.12` benchmark is justified.
- [ ] Stochastic cancellations or price changes are a new pre-registration.
- [ ] Keep this task independent of the spatial, fault, and composition tiers.
