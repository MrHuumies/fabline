# Coverage review — generative layout line (0118–0122)

- **Status:** complete; scope recommendation
- **Date:** 2026-11-30
- **Scope:** splitter/merger grammar and task-layer layout generation
- **Related:** [coverage map](coverage-map.md),
  [0.19.0 review](coverage-review-0.19.0.md),
  [layout grammar task](tasks/layout-grammar.md), RFC 0041, ADR 0055

> **Point-in-time review.** The living coverage map is
> [`coverage-map.md`](coverage-map.md).

> **Follow-up (0123–0125).** The functional target was implemented as
> [`factory.layout.conditional.v1`](tasks/layout-conditional.md). A
> high-throughput frequency policy beats random but stays 0.37–0.55 below the
> scripted spine oracle. A 0124 action MLP was mixed (mean 0.535 vs 0.516
> frequency). A 0125 per-belt structural policy is positive: mean 0.785 vs
> 0.546 frequency, with more unique successes on every configuration, and the
> explicit spine flag is not necessary. No benchmark freeze; a graph/tree
> encoder without hand-engineered ancestor features is the next slice.

## Summary

The splitter/merger grammar solved the content problem: 0118 gives **368–1,407
unique valid layouts** per configuration. The task-layer generative line is now
saturated, however:

- unconstrained token n-grams fail (0119);
- grammar-aware action policies pass (0120, 0122);
- a small GRU token model improves on n-grams but still fails (0121);
- random, frequency, and neural action policies all pass the current diversity
  gates.

Another sampler would be a **non-discriminating control**, not a new benchmark.
The next generative step needs a **functional target** (throughput/constraint)
or **world-level splitter/merger entities**, not another token/action model.

## Evidence

| Experiment | Result | Decision |
|---|---|---|
| 0118 grammar audit | 368–1,407 unique valid layouts; 0 invalid; split coverage 1.00 | content-ready |
| 0119 n-gram tokens | parse 3.0–5.5%; validity 0.5–2.5% | closed |
| 0120 frequency actions | 100% valid; unique 0.44/0.54; novelty 0.273/0.380 | positive control |
| 0121 GRU tokens | parse 48.5–63%; validity 29.5–43.5% | closed |
| 0122 neural actions | 100% valid; unique 0.525/0.705; novelty 0.295/0.355 | positive control |

The action-level policy is the valid path. Token-level generation is closed at
these budgets.

## Why the current task is saturated

The task-layer layout generation has no functional objective beyond validity
and diversity:

- every action-level policy is valid by construction;
- random, frequency, and neural samplers all produce diverse layouts;
- the biased control is the only failure, and it is intentionally trivial;
- target item/budget are implicit in the configuration, so there is no
  conditional trade-off to learn.

A benchmark needs a target that is **not** satisfied by every valid layout. The
natural options are:

1. **Functional target:** throughput, latency, cost, or a bottleneck target,
   requiring a flow/throughput simulator.
2. **Conditional target:** a structural constraint that random rejection cannot
   hit efficiently, with a scripted constructive ceiling and a learned policy.
3. **World-level entities:** real splitter/merger item routing in `FactoryWorld`,
   with throughput and backpressure.

## Recommendation

Do **not** add another task-layer sampler or freeze a generative benchmark on
the current action policy.

The next scope should be one of:

- **Functional layout target** — add a lightweight series-parallel flow model,
  label layouts by output rate/latency, and test conditional generation or
  throughput prediction.
- **Opt-in world splitter/merger entities** — add item routing/backpressure to
  `FactoryWorld`, with frozen-hash tests and a separate RFC/ADR.

Recommendation: **functional target first**. It uses the existing grammar and
creates a real objective without touching canonical world physics. World
entities are the larger follow-up if the functional task discriminates. The
functional target is now implemented (0123); a graph/tree encoder without
hand-engineered ancestor features is the current next step after the positive
0125 structural baseline.

## Do not

- Freeze a benchmark where random, frequency, and neural action policies all
  pass the same gates.
- Tune 0119/0121 token models or 0120/0122 action models.
- Call the action policy a general layout generator beyond this grammar.
- Add splitter/merger world entities without a separate opt-in design and
  frozen-hash tests.

## Next

1. Owner decision: functional layout target or world entities.
2. Functional target: define a small flow model and a conditional/throughput
   task before any model benchmark.
3. Keep `factory-v0.18` and earlier benchmarks frozen.
4. Re-run the full check and export after the scope decision.
