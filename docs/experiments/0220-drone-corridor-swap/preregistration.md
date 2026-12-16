# Experiment 0220 — Four-drone corridor-swap canonical collision task audit

- **Status:** preregistered
- **Date:** 2026-12-16
- **Type:** world #2 / canonical multi-drone corridor collision task audit
- **Task:** `world.drone.corridor-swap.v1`
- **Code:** `src/fabline/harness/drone_corridor_swap.py`
- **CLI:** `python -m fabline drone-corridor-swap`
- **Benchmark:** none; `drone-v0.1` is frozen and untouched
- **Related:** RFC 0050, ADR 0067, ADR 0103, ADR 0104,
  experiments 0216–0219

## Question

Can opt-in canonical collision support a four-drone **corridor convoy swap**
with a clean settle-aware scripted teacher, without the parked-neighbor settling
artifact of the earlier circular crossing? Four drones ride a single seeded
horizontal lane: two left-side drones and two right-side drones exchange
positions; independent PD collides, the settle-aware all-pairs teacher passes
cleanly, and hover/random fail.

## Pilot (disclosed)

Policy gains and settle behavior were selected on pilot seeds 230150–230169
with a stability check on 240150–240169; formal seeds 250150–250169 were not
inspected before this pre-registration.

Geometry: 100×100 plane; seeded lane `y ~ U(40, 60)`; all four drones start on
the lane at ordered x ranges: left-rear `(8,16)`, left-front `(24,32)`,
right-front `(68,76)`, right-rear `(84,92)`; starts are `(left_rear,
left_front, right_rear, right_front)` and targets swap each pair to its
opposite-side position. Canonical collision radius 1.0; 1,500 max steps;
independent teacher gains `kp=0.2`, `kd=0.5`, `avoid_radius=25`,
`repulsion=4.0`, `side_gain=4.0`, `settle_radius=5.0` (within 5 units of its
own target a drone stops applying mutual avoidance and just settles, while
moving drones still avoid it).

| Policy (230150–230169) | Task success | World success | Collisions | Min min sep | Steps | Score |
|---|---:|---:|---:|---:|---:|---:|
| independent | 0.00 | 0.00 | 1.00 | 0.00 | 136.7 | 0.212 |
| separation-aware | 1.00 | 1.00 | 0.00 | 7.47 | 502.3 | 10.424 |
| hover | 0.00 | 0.00 | 0.00 | 8.75 | 1500.0 | 0.000 |
| random | 0.00 | 0.00 | 0.15 | 0.94 | 1500.0 | 0.012 |

The 240150–240169 stability slice gives independent 0.00 / 1.00 collisions,
teacher 1.00 / 0 collisions / min min sep 7.85, hover/random 0.00 success.

## Method

- Task `world.drone.corridor-swap.v1`: four drones on a single seeded lane;
  left-rear/left-front and right-front/right-rear positions swap across the
  corridor; canonical `drone_collision_radius=1.0`; no task-layer separation
  check; task success = world success (all four alive and at targets).
- Policies: independent PD, all-pairs right-hand separation-aware PD with
  settle behavior, hover, per-seed random.
- Formal evaluation: fresh seeds 250150–250169; 1,500 max steps; collision rate
  = any drone dead; report min pairwise separation; replay separation-aware seed
  250150.
- No change to default world behavior or frozen `drone-v0.1`; no learned
  baseline in this task audit; no benchmark freeze.

## Gates

| Gate | Threshold |
|---|---|
| H1 collision active | independent collision ≥0.80 and task success ≤0.20 |
| H2 separation-aware success | task success ≥0.80, world success ≥0.80, collisions ≤0.05 |
| H3 separation gap | separator ≥ independent +0.60 |
| H4 hover/random fail | both task success ≤0.20 |
| H5 separation-aware margin | min min separation ≥4 × collision_radius (4.0) |
| H6 replay/hash | exact |
| H7 cost | seeds/steps/radius/policies reported |

## Freeze rule

- All gates pass: corridor multi-drone task audit valid; no benchmark freeze.
- H1 fail: collision does not trigger; fix/test core before task.
- H2–H5 fail: teacher/settle geometry invalid; report honestly, do not tune on
  formal seeds.
- H6–H7 fail: determinism/reporting issue; fix before interpreting.
- Do not tune geometry, gains, settle radius, seeds, task, or world defaults on
  formal evaluation; do not freeze a benchmark.

## Do not

- Change default-config behavior or frozen `drone-v0.1`.
- Add learned baselines or benchmark freeze here.
- Mix drone and factory scores.
