# ADR 0056 — Opt-in world splitter/merger entities

- **Status:** accepted; phases 1–2 implemented; 0127 splitter-positive/merger-mixed; 0128 ceiling positive; 0129 macro ranker negative; 0130 backpressure positive; 0131 control env positive; 0132 search negative (shallow); 0133 order-aware positive but modest; BC/search or close next
- **Date:** 2026-11-30
- **Related:** RFC 0042, RFC 0041, ADR 0055, experiments 0118–0126,
  [generative coverage review](../coverage-review-generative.md)
- **Predecessor:** `factory-v0.18` and earlier benchmarks remain immutable

## Context

The task-layer splitter/merger grammar (0118) and its functional flow target
(0123) are positive. The structural policy (0125) and the graph/tree policy
(0126) reach mean maximum-throughput success 0.785 and 0.8075, without changing
`FactoryWorld`. They are still a static proxy: no item movement, no one-item
buffers, and no blocked-output backpressure.

`FactoryWorld` already has discrete items, belt capacity one, a deterministic
push model, stable entity IDs, and a fixed logistics phase. Splitter/merger
entities can therefore be added as a logistics-only mechanic without a new tick
phase.

The compatibility risk is versioning: adding `EntityType` members can change
action masks, entity observations, sensor normalization, and the canonical
hash. The default world must remain byte-identical.

## Decision

Accept **opt-in splitter/merger entities** under RFC 0042:

- `JunctionConfig(enabled=False)` with a clockwise side output and an
  alternate-output splitter policy;
- `EntityType.SPLITTER = 6`, `EntityType.MERGER = 7`;
- build/remove/rotate only when enabled;
- splitter: one held item, one output attempted per tick, phase flips only on a
  successful push;
- merger: one held item, accepts from any side, lowest stable producer ID wins;
- no new tick phase; routing runs inside logistics;
- `route_phase` is canonical only when nonzero;
- default action mask and default observations are unchanged;
- junction worlds use a separate `junction_action_mask` and a `junctions`
  observation view;
- base observation adapters reject junction entities rather than silently
  reinterpreting type IDs;
- sensor normalization uses `BASE_ENTITY_TYPE_COUNT = 5`;
- no benchmark freeze, throughput label, or policy in this slice.

Implementation is phased: core routing, hash tests, the junction observation,
and base-view rejection are implemented. The throughput/backpressure audit is
next. A benchmark freeze is a separate decision.

## Consequences

- The world can answer whether split/merge routing survives real item movement
  and backpressure.
- The default world, action space, observations, events, and hashes stay
  unchanged; frozen benchmarks are untouched.
- The project gains a new opt-in action/observation version and additional
  tests.
- Junction entities are not a full belt-lane system: one item, two outputs, no
  filters, no priorities, no faults.
- The task-layer flow model remains the cheap proxy and the world mechanic is
  the validation surface.

## Alternatives

- **Keep the task-layer proxy only.** Rejected: it cannot answer the
  backpressure question.
- **Overload `EntityType.BELT` with a junction mode.** Rejected: it complicates
  belt observations, rendering, and conflict semantics, and hides a new
  mechanic behind an existing type.
- **Add full belt lanes and underground belts first.** Rejected: much larger
  scope; one-item routing is enough for the first discriminative test.
- **Change the default action/observation shapes.** Rejected: it would break
  frozen tasks and hashes for no research gain.

## Follow-ups

- [x] Implement core state/config/actions/logistics, junction action mask, and
  default-hash tests.
- [x] Add `junctions` observation, base-view rejection, and headless smoke tests.
- [x] Audit throughput/backpressure (0127): splitter positive, merger mixed.
- [x] Design and audit a fixed-downstream task (0128): split+merge ceiling.
- [x] Audit the macro ranker (0129): negative, binary gear label.
- [x] Add backpressure prediction (0130): positive on 14 variants.
- [x] Add free-form control env and scripted/random baselines (0131).
- [x] Audit search (0132): negative, random finds the ceiling faster.
- [x] Add build-order-aware control (0133): positive but only 3 gears.
- [ ] Add BC/search or close the control line.
- [ ] Pin `JunctionConfig` in replay manifests for junction-enabled runs.
- [ ] Audit throughput/backpressure against the 0123–0126 proxy.
- [ ] Decide separately whether a benchmark freeze is justified.
- [ ] Keep the frozen ladder unchanged.
