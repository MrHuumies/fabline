# RFC 0042 — Opt-in world splitter/merger entities

- **Status:** accepted; phases 1–2 implemented; 0127 splitter-positive/merger-mixed; 0128 ceiling positive; 0129 macro ranker negative; 0130 backpressure prediction positive (14 variants); larger dataset/free-form control next
- **Author:** FABLINE
- **Date:** 2026-11-30
- **Related:** [coverage map](../coverage-map.md),
  [generative coverage review](../coverage-review-generative.md), ADR 0056,
  RFC 0041, [layout grammar task](../tasks/layout-grammar.md), experiments
  0118–0126
- **Predecessor:** task-layer functional line 0123–0126 is positive; the
  world-level follow-up was deferred by RFC 0041

## Summary

Add **opt-in splitter and merger entities** to `FactoryWorld` with item-level
routing and backpressure. A splitter alternates two outputs; a merger accepts
from any adjacent input and pushes forward. Both hold one item, so blocked
outputs create visible backpressure.

The default world, action space, observations, events, and hashes remain
unchanged. Junction entities are built only when `JunctionConfig(enabled=True)`
is supplied. A new `junctions` observation view is required for junction states;
the frozen views are not silently reinterpreted.

## Why

The task-layer flow model (0123) and its policies (0125, 0126) are positive, but
they are a static proxy. The next question is whether split/merge routing
survives real item movement, one-item buffers, and blocked pushes in the
canonical world. That is a new mechanic, not another task-layer sampler.

The world already has discrete items, belt capacity one, a deterministic push
model, stable entity IDs, and a fixed logistics phase. Splitter/merger entities
fit that contract without a new tick phase.

## Scope

### Config

```python
@dataclass(frozen=True)
class JunctionConfig:
    enabled: bool = False
    splitter_side: str = "clockwise"   # primary = facing, secondary = side
    splitter_policy: str = "alternate" # phase 0 primary, phase 1 secondary
    junction_capacity: int = 1
```

Validation rejects unknown policies/sides and non-positive capacity. The
default is disabled.

### Entity types

- `EntityType.SPLITTER = 6`
- `EntityType.MERGER = 7`

Both are `Entity` records with `direction`, `built_tick`, one-item
`output_buffer`, `blocked_ticks`, and a new `route_phase: int = 0` field used by
splitters (mergers leave it zero).

`Entity.canonical()` includes `route_phase` only when nonzero, preserving the
default canonical form and hashes. Junction entities appear in the canonical
entity list only when built, so default states are byte-identical.

### Build, remove, rotate

Phase 1 implements the core state, build actions, action mask, logistics routing,
events, and default-hash guard. Phase 2 adds the `junctions.v1` observation and
base-view rejection. A throughput/backpressure task remains pending.

- `ActionOp.BUILD` accepts `SPLITTER`/`MERGER` only when junctions are enabled.
- They require an empty tile, respect the entity budget, and require a direction.
- Remove and rotate work like belts. Rotating a splitter keeps its route phase;
  the next push uses the new facing/side geometry.
- The default `action_mask` shape `(5, 5, H, W, 4)` is unchanged. Junction worlds
  use `junction_action_mask` with shape `(5, 8, H, W, 4)` and the same semantics
  for the first five entity columns.

### Routing

Both entities participate only in the existing **logistics** phase.

**Splitter**

- Accepts any item from any adjacent producer when its one-item buffer is empty.
- On its push turn, if it holds an item:
  - phase `0` targets the facing cell;
  - phase `1` targets the clockwise side cell;
  - exactly one target is attempted per tick;
  - on a successful move, the item leaves and `route_phase` flips;
  - on a blocked move, the item stays, `blocked_ticks` increments, and an
    `item_blocked` event with reason `route_blocked` is emitted.
- It does not try the other output in the same tick. Backpressure is the point.

**Merger**

- Accepts any item from any adjacent producer when its one-item buffer is empty.
- Pushes its held item forward exactly like a belt.
- If several producers target the same merger in one tick, the lowest stable
  producer entity ID wins; the others block. This reuses the existing push
  conflict rule.

**Receiver rules**

- Splitter/merger accept one item if empty; item type is unrestricted.
- A one-slot receiver accepts at most one item per tick. The existing
  `accepted_belts` guard is generalized to one-slot entities, preserving belt
  behavior.
- Power and fault behavior follow belts: junction entities are skipped as
  producers when unpowered; they do not fault in v1.

### Tick order

No new phase. The order is unchanged:

1. tick start;
2. telemetry;
3. power;
4. machines;
5. logistics (splitters, mergers, belts, machines, miners, depots);
6. finish tick.

Route phase changes only inside logistics, only on a successful splitter push.
No hidden updates in observations or the renderer.

### State and determinism

- `route_phase` is canonical only when nonzero.
- Stable entity IDs and the existing sorted-intent order decide conflicts.
- No RNG and no time-seeded behavior. Same seed plus actions equals the same
  state hash.
- Replay records and manifests must pin `JunctionConfig` when it is enabled;
  no current frozen replay or benchmark uses junction mode.
- Default states remain byte-identical; a frozen-hash test gates this.

### Events

Existing event kinds remain valid. Add:

```text
splitter_routed   {entity_id, item, to, phase}
merger_received   {entity_id, item, from}
```

`item_moved` is still emitted for the actual move. `item_blocked` carries the
existing `reason` field; junction blocks use `route_blocked` or
`receiver_full`.

### Observation

Implemented as `junctions.v1`:

- entity features: splitter/merger one-hot, position, direction, route phase,
  held item, blocked ticks, built tick;
- adjacency: splitter primary/secondary push edges, merger forward edge;
- spec name `junctions`, version `0.1.0`, graph format.

The default `grid`, `entities`, `vector`, `production`, `power`, and `sensors`
views keep their shapes and values on default worlds. They are **not valid** for
junction-enabled states: calling a base view with a junction entity raises a
typed error instead of silently misencoding type 6/7. `BASE_ENTITY_TYPE_COUNT`
stays 5 in the base adapters so sensor normalization is unchanged.

### Compatibility matrix

| Surface | Default | Junction opt-in |
|---|---|---|
| `FactoryConfig` | unchanged | plus `JunctionConfig` |
| `EntityType` | 1–5 | adds 6/7 |
| action mask | `(5, 5, H, W, 4)` | `(5, 8, H, W, 4)` |
| `grid` / `entities` / `vector` | unchanged | rejected for junction states |
| `junctions` view | absent | required (implemented) |
| `sensors` | base count 5 | junction entities out of domain |
| entity hash | unchanged without junctions | includes `route_phase` |
| events | unchanged | adds splitter/merger events |
| generator | no junctions | opt-in test line only |
| frozen benchmarks | untouched | untouched |

## Non-goals

- Full belt lanes, underground belts, priority splitters, filters, or routers
  with more than two outputs.
- Resource costs, power-network redesign, or junction faults.
- A frozen benchmark, throughput label, or policy in this slice.
- Renderer polish; a simple color/phase glyph is enough for debugging.
- Changing any frozen task, split, seed, label, baseline, or expected summary.

## Risks

- **Action-space versioning.** Adding entity types can break fixed action masks.
  Mitigation: default mask shape unchanged; junction mask is a separate,
  versioned surface.
- **Observation ambiguity.** Base entity features index types 1–5. Mitigation:
  reject junction entities in base views; require the `junctions` view.
- **Sensor normalization.** `len(EntityType)` changes with new members.
  Mitigation: base adapters use `BASE_ENTITY_TYPE_COUNT = 5`; junction states
  are out of domain for sensors.
- **Conflict semantics.** Multiple producers into one merger must be
  deterministic. Mitigation: lowest stable entity ID wins, tested directly.
- **Scope creep.** A splitter/merger entity is not a full belt-lane system.
  Keep v1 to one-item routing and one side output.

## Implementation status (phase 1)

Implemented in `src/fabline/worlds/factory/junctions.py`,
`state.py`, `actions.py`, and `world.py`:

- opt-in `JunctionConfig`;
- splitter/merger entity types and `route_phase`;
- build/remove/rotate and `junction_action_mask` `(5, 8, H, W, 4)`;
- alternating splitter routing and one-item merger routing;
- `splitter_routed`/`merger_received` events;
- `BASE_ENTITY_TYPE_COUNT = 5` for sensor compatibility;
- default-hash regression tests.

`tests/unit/test_junctions.py` covers the default hashes, opt-in build rules,
splitter alternation/backpressure, merger conflict resolution, and determinism.
`tests/unit/test_junction_observation.py` covers the `junctions.v1` features and
adjacency, base-view rejection, the builder, and determinism.

Experiment 0127 audits four fixed layouts. Split-only matches two parallel lines
(52 gears) with one miner and 488 vs 1390 blocked ticks. Split+merge raises gears
over linear (36 vs 26) but costs 2251 blocked ticks and 2.25 gears/entity; the
shared assembler is the bottleneck. The merger is a routing/backpressure
primitive, not a throughput multiplier at these capacities. Experiment 0128
fixes one assembler and a single input corridor; split+merge then becomes the
scripted ceiling (36 gears vs 26/26; random mean 29.3) at 3131 blocked ticks and
2.40 gears/entity. Experiment 0129 finds the macro throughput ranker negative:
across 14 variants the gear label is only 26/36, while blocked ticks have 14
distinct levels. Experiment 0130 predicts blocked-per-entity from the initial
`junctions.v1` graph and is positive: graph MAE 18.94 vs mean 31.30, Spearman
0.864, beating count and positional baselines. Experiment 0131 adds a free-form
control env: scripted split 36, linear/merge 26, random mean 10.84 over 50
episodes. Experiment 0132 compares CEM and random search: CEM first hits 36 at
episode 126 vs random 81, and CEM's final population has 0/64 at 36. Experiment
0133 makes the world tick between builds: flow/interleave 31, reverse 28,
random mean 9.04 (max 29), interval-0 parity 36/26. The order effect is only 3
gears; BC/search or closure is next.

## Test plan

1. **Default unchanged.** Fixed seed/state hash equals the pre-change hash;
   default action-mask shape is unchanged; build splitter/merger is rejected
   when disabled.
2. **Splitter alternation.** A splitter with two open outputs sends items
   primary, secondary, primary, ...; `route_phase` flips only on success.
3. **Splitter backpressure.** With the selected output blocked, the item stays,
   `blocked_ticks` increments, and the phase does not flip; unblocking resumes.
4. **Merger.** Two producers feed one merger; only one item is accepted per tick;
   the lowest stable producer ID wins; the held item moves forward when open.
5. **Determinism.** Same seed plus the same build/rotate actions gives the same
   state hash and event sequence across two runs.
6. **Observation isolation.** Base views raise on junction states; the
   `junctions` view encodes type, direction, phase, and held item; default views
   are unchanged.
7. **Action mask.** Junction mask shape and legality; remove/rotate; entity
   budget.
8. **Headless smoke.** A short split/merge line runs 200 ticks with no renderer,
   no GPU, and no ML stack.
9. **Export.** Private/public export and the scrub gate remain clean.

## Implementation phases

1. Core state, config, build actions, logistics, events, default-hash test.
2. `junctions` observation, action-mask version, headless smoke.
3. Throughput/backpressure audit and a task/benchmark decision; no freeze until
   the audit is discriminative and a separate freeze decision is made.

## Decision requested

Approve the opt-in contract and phased implementation. Default behavior and the
frozen ladder must remain unchanged.
