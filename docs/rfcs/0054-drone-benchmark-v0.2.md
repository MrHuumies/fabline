# RFC 0054 — Second drone benchmark scope (`drone-v0.2`)

- **Status:** scope approved by owner 2026-12-25; draft package implemented
  (ADR 0133); formal fresh draft block passes 9/9 reference gates and
  expected-summary check 0 mismatches; pre-freeze audit complete; **frozen
  2026-12-25 by ADR 0134** (tag `drone-v0.2`)
- **Date:** 2026-12-25
- **Related:** RFC 0046, RFC 0049, RFC 0050, RFC 0051, ADR 0067, ADR 0098,
  ADR 0101–0103, ADR 0131, ADR 0132, experiment 0248,
  [world card](../worlds/drone.md),
  [benchmark protocol](../benchmark.md), first full audit (2026-12-25,
  private report; AUD-006 fixed, AUD-007 accepted manual CI policy),
  [ADR 0133](../decisions/0133-drone-benchmark-v0.2.md),
  [ADR 0134](../decisions/0134-drone-v0.2-freeze.md)
- **Benchmark ID:** `drone-v0.2` (frozen 2026-12-25; tag `drone-v0.2`)
- **World:** `drone` world #2, world version `0.1.0`
- **Isolation:** parallel to frozen `drone-v0.1` and the factory ladder; never
  mixed with either

## Summary

`drone-v0.1` froze four two-drone/partial-observability/collision tasks on
2026-12-16. Since then, experiments 0220–0248 added strong four-drone
multi-agent mechanics with task-layer corridor/formation constraints and
canonical collision, plus prediction diagnostics. The first full audit
(2026-12-25) found no blockers but recorded two owner follow-ups
(AUD-006 frozen-doc wording, AUD-007 disabled remote CI).

This RFC proposes that **`drone-v0.2` be a bounded four-drone
multi-agent/formation suite of three fixed-geometry tasks**:

1. `world.drone.corridor-swap.v1` (v0.1.3) — four-drone single-lane canonical
   collision corridor swap;
2. `world.drone.formation-convoy.v1` (v0.1.6) — rotating formation corridor
   convoy with formation-radius/corridor task-layer constraints;
3. `world.drone.moving-formation.v1` (v0.1.0) — moving-target rotating
   formation convoy with the same task-layer constraints.

The suite is deliberately small: each task has a clean scripted teacher,
positive local-view DAgger reference baseline, trivial-floor separation, exact
replay, and a distinct multi-agent axis. Robustness sweeps (geometry, range,
wind, noise, delay, travel-span, velocity, offline recovery) stay **outside**
the core fixed-geometry suite as separate diagnostics/OOD probes. No
`drone-v0.2` code, runner, expected summary, or tag is created until the owner
approves this scope.

## Why these three tasks

| Task | Axis | Strong evidence | Known boundary (outside core) |
|---|---|---|---|
| `world.drone.corridor-swap.v1` | 4-drone single-lane canonical collision swap | Task audit positive (0220): settle-aware teacher 1.00 / 0 collisions / min sep 7.62; independent collides 1.00/dies; hover/random fail. Local DAgger 1.00 / 0 collisions / min sep 6.97 vs BC 0.00 / 1.00 collisions (0221) | Geometry robustness mixed (0222: edge_lane_high 0.85, H5 fails); geometry-coverage mixed (0223: heldout_compact_x 0.30, H6 fails). Core task fixes default geometry; shift probes stay outside |
| `world.drone.formation-convoy.v1` | 4-drone rotating formation + corridor constraints + canonical collision | Task audit positive (0224, 9/9): formation teacher 1.00 task/world / 0 collisions / 0 formation+corridor violations / min sep 9.43 / peak radius 8.85; independent collides 1.00; generic avoidance 0.00 task / 1.00 violations. Local DAgger 1.00 / 0 collisions / 0 violations / min sep 9.06; BC fails 0.05 / 0.40 collisions (0225) | Geometry robustness mixed (0226: travel wide 0.50 / far 0.00 formation violations, H6 fails); travel-span coverage positive (0227); noise (0228/0229) and delay (0230) mixed; these are robustness probes, not core gates |
| `world.drone.moving-formation.v1` | 4-drone moving-target rotating formation + constraints + canonical collision | Task audit positive (0231, 9/9): moving teacher 1.00 / 0 collisions / 0 violations / min sep 9.94 / peak radius 9.88; independent collides 1.00; generic avoidance 0.00 task / 1.00 violations. Local DAgger 1.00 / 0 collisions / 0 violations / min sep 9.90; BC fails 0.00 / 0.80 collisions (0232); geometry/velocity coverage positive (0234, 13/13); delay coverage positive (0237, 12/12); velocity coverage positive (0240, 12/12) | Wind mixed (0238), noise mixed (0235/0241), offline velocity coverage mixed (0244/0245), reverse weighting negative (0246), crossing-swap geometry/range 0247 unrelated to moving formation; keep robustness probes outside core |

### Excluded or deferred from `drone-v0.2`

- **Prediction/world-model tasks** (`world.drone.control-dynamics.v1` 0242;
  `world.drone.event-dynamics.v1` 0248): different metric family (MSE/MAE/
  cosine), 0242 is linear-saturated in-distribution, and 0248 is mixed (H7/H8
  OOD shifts fail). Keep as diagnostics; a future prediction benchmark needs
  its own scope and pre-registration.
- **`world.drone.crossing-swap.v1` task-layer separation diagnostic**: overlaps
  v0.1 `collision-swap`; 0247 geometry × range coverage is useful robustness
  evidence, not a separate core v0.2 task.
- **Four-drone collision crossing (0218/0219)**: teacher settling / mixed
  learned baseline remain unresolved per RFC 0051; do not promote.
- **Delay, bouncing-target, report-precision/calibration, wind/noise, geometry/
  range, travel-span, velocity, offline recovery sweeps**: robustness/OOD
  probes outside the fixed-geometry core suite.
- **3D/attitude/contact/manipulation** and **renderer/human-data requirement**:
  out of scope.
- **PPO/SAC baseline**: not required for v0.2; state explicitly in the card if
  omitted, as in v0.1.

## Proposed contract and protocol

- **Task contracts:** keep task IDs and versions unchanged as implemented
  (`corridor-swap` 0.1.3, `formation-convoy` 0.1.6, `moving-formation` 0.1.0);
  no canonical world/physics/collision changes; task-layer constraints stay
  task-layer; fixed default geometry/velocity for all three tasks.
- **Splits (proposed; verified unused across tracked repo on 2026-12-25):**
  train/DAgger seed range `[320000, 324000)`, validation seeds
  `326000–326009`, fresh held-out test seeds `328000–328009`; never reuse
  development seeds (0220–0248 used 250/440/490/670 etc.) or v0.1 test seeds
  (`312000–312009`) or retired draft `311000–311009`. Pin exact per-task
  teacher/DAgger seed lists and split digest in the spec.
- **Baselines:** hover and seeded-random floors; task-specific scripted
  teacher (settle-aware all-pairs/separation-aware teacher for corridor;
  formation teacher for formation-convoy; moving-slot teacher for
  moving-formation); compact local-view feedforward BC/DAgger MLP references
  (`StandardScaler + MLPRegressor(64,64,max_iter=300,random_state=0)`) at
  validation-selected budgets; optional Torch recurrences excluded as in v0.1.
- **Gates (reference task-validity, not method-specific learned gates):**
  scripted teacher success ≥0.80 with zero/low collision and zero formation/
  corridor violations where applicable; independent/trivial hover and random
  floors ≤0.20 success (and collision floor for independent where applicable);
  exact replay for all three tasks; valid disjoint split manifest. Learned BC/
  DAgger values reported as reference evidence, including negative/mixed
  values, not gates. Exact thresholds/gates H1–Hk pinned in the benchmark spec
  and preregistration before fresh test seeds are run.
- **Metrics:** primary task success; secondary mean score, collision rate,
  formation/corridor violation rates, min separation, peak formation radius,
  steps, final distance; 95% bootstrap seed CIs (≥10 test seeds); exact replay
  hashes; compute/rows/episodes/seconds accounting.
- **Runner/artifacts (after approval):** `benchmark-drone-v02` CLI,
  `benchmarks/drone-v0.2/{benchmark.toml,spec.md,card.md,freeze-review.md,expected/summary.json}`,
  expected-summary check; tag and freeze only after fresh test block and
  explicit owner approval.

## Pre-freeze prerequisites

- Resolve or explicitly accept audit follow-ups **AUD-006** (frozen-benchmark
  doc wording; docs-only owner decision) and **AUD-007** (re-enable remote CI
  and add a `drone-v0.1` expected-check workflow); remote CI should be green
  for the v0.2 implementation commit.
- Do not modify frozen `drone-v0.1` (tag/expected summary), `factory-v0.19`,
  or any frozen benchmark asset; v0.2 uses fresh seeds and its own expected
  summary.
- Run a freeze audit before requesting owner approval; public export/scrub must
  stay clean and private-only audit files stay private.

## Decision (approved 2026-12-25)

Owner approved:

1. the three-task `drone-v0.2` scope (corridor-swap, formation-convoy,
   moving-formation) versus adding/deferring any task;
2. fixed-default-geometry core with robustness sweeps excluded;
3. proposed fresh seed ranges `[320000, 324000)`, `326000–326009`,
   `328000–328009`;
4. task-validity reference-gate protocol (learned baselines reported, not
   gated) and no freeze until fresh test block + freeze audit + explicit owner
   approval.

Implementation is tracked in ADR 0133 and
`benchmarks/drone-v0.2/preregistration.md`; the formal fresh block, freeze
audit, and explicit owner approval completed on 2026-12-25 (ADR 0134; frozen,
tag `drone-v0.2`).
