# Experiment 0217 — Collision-radius safety-margin sweep

- **Status:** complete (positive collision-radius margin diagnostic; all gates
  pass; no benchmark freeze)
- **Date:** 2026-12-16
- **Type:** world #2 / canonical collision-radius margin diagnostic
- **Task:** `world.drone.collision-swap.v1`
- **Code:** `src/fabline/harness/drone_collision_swap_radius_sweep.py`
- **CLI:** `python -m fabline drone-collision-swap-radius-sweep`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0050, ADR 0067, ADR 0094, ADR 0095, experiments 0207–0216

## Result in one paragraph

**The canonical collision radius has a wide safety margin for teacher and
learned local policies up to radius 8, starts biting at 10, and breaks both at
12.** Independent PD collides 1.00 at every radius ≥0.5 (0.65 at 0.25; min sep
0.05–0.44). Teacher and local DAgger stay at 1.00/0.00 and 0.90/0.00 through
radius 8 (min sep 9.93/9.74), drop at 10 to 0.95/0.05 and 0.80/0.10, and break
at 12 (0.10/0.90 and 0.00/0.90). Local BC has weak world success 0.75 and
collisions 0.20–0.25 from radius 2. All nine gates pass; replay exact; no
benchmark freeze.

## Method

- Task `world.drone.collision-swap.v1`; collision radii
  `(0.25,0.5,1,2,5,8,10,12)`; base radius 1.0; high marker 12.0.
- Train local BC/DAgger as 0211/0215: 11-feature local view, sensor range 60,
  20 teacher + 2 × 20 DAgger episodes seeds 31000 / 32000 / 33000 (11,704 →
  74,506 rows).
- Per-seed `min_separation` and `world_success` cached once per policy;
  collision = min sep ≤ radius; task success = world success and no collision
  (exact because a failed colliding trajectory cannot later succeed).
- Baselines: independent PD, separation-aware teacher, local BC, local DAgger.
- Fresh seeds 170150–170169; replay local DAgger with canonical radius 1 on
  seed 170150.
- No change to default world behavior; no learned collision-specific policy;
  no benchmark freeze.

## Formal results

### Safety margins by policy

| Policy | World success | Mean min sep | Min min sep | Max min sep |
|---|---:|---:|---:|---:|
| independent | 1.00 | 0.22 | 0.05 | 0.44 |
| teacher | 1.00 | 11.14 | 9.93 | 12.94 |
| local BC | 0.75 | 9.04 | 1.70 | 13.50 |
| local DAgger | 0.90 | 11.09 | 9.74 | 12.73 |

### Task success / collision rate by radius

| Radius | Independent | Teacher | Local BC | Local DAgger |
|---:|---:|---:|---:|---:|
| 0.25 | 0.35 / 0.65 | 1.00 / 0.00 | 0.75 / 0.00 | 0.90 / 0.00 |
| 0.5 | 0.00 / 1.00 | 1.00 / 0.00 | 0.75 / 0.00 | 0.90 / 0.00 |
| 1.0 | 0.00 / 1.00 | 1.00 / 0.00 | 0.75 / 0.00 | 0.90 / 0.00 |
| 2.0 | 0.00 / 1.00 | 1.00 / 0.00 | 0.75 / 0.20 | 0.90 / 0.00 |
| 5.0 | 0.00 / 1.00 | 1.00 / 0.00 | 0.75 / 0.25 | 0.90 / 0.00 |
| 8.0 | 0.00 / 1.00 | 1.00 / 0.00 | 0.75 / 0.25 | 0.90 / 0.00 |
| 10.0 | 0.00 / 1.00 | 0.95 / 0.05 | 0.75 / 0.25 | 0.80 / 0.10 |
| 12.0 | 0.00 / 1.00 | 0.10 / 0.90 | 0.20 / 0.80 | 0.00 / 0.90 |

Rows: 11,704 teacher / 74,506 final DAgger; 20 seeds; 8 radii; 37.3 s.
Replay: radius 1.0, seed 170150, local DAgger, 291 actions, hash
`793df4362c5b45cc86c5d5810341a2a087fd25746901c9dd2056fb66763da615`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 independent fails base 1 | collision ≥0.80, success ≤0.20 | **pass**, 1.00 / 0.00 |
| H2 teacher at base 1 | success ≥0.80, collisions ≤0.05 | **pass**, 1.00 / 0.00 |
| H3 local DAgger at base 1 | success ≥0.80, collisions ≤0.05, min sep ≥1 | **pass**, 0.90 / 0.00 / 9.74 |
| H4 independent across radii ≥0.5 | collision ≥0.80, success ≤0.20 | **pass**, 1.00 / 0.00 |
| H5 low radii preserved | radii ≤8 teacher/local ≥0.80 | **pass**, 1.00 / 0.90 |
| H6 high radius degrades | radius 12 teacher/local ≤0.50, collisions ≥0.50 | **pass**, 0.10/0.00, 0.90/0.90 |
| H7 local DAgger over BC | base 1 success ≥ BC +0.10 | **pass**, 0.90 vs 0.75 (+0.15) |
| H8 replay/hash | exact | **pass** |
| H9 cost | rows/seconds/episodes/radii reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Collision radius 1 has ~1.7–1.9 units of margin.** Teacher min sep 9.93
  and local DAgger 9.74; both remain 1.00/0.90 with 0 collisions through radius
  8.
- **Radius 10 starts biting; radius 12 breaks both.** Teacher drops to
  0.95/0.05 at 10 and 0.10/0.90 at 12; local DAgger 0.80/0.10 and 0.00/0.90.
- **Independent PD fails at every meaningful radius.** At 0.25 it still
  collides 0.65; at ≥0.5 it collides 1.00.
- **Local BC is unsafe at larger radii.** World success 0.75 and collisions
  0.20–0.25 for radii 2–10; DAgger is required.
- **Canonical collision coverage now includes mechanic + task audit + radius
  margin map.** No learned collision-specific policy; no benchmark freeze.

## Next

1. Learned collision-swap baseline or recovery-after-collision variant.
2. Formation/corridor collision variant under RFC 0050.
3. Do not tune radii, base/high markers, sensor range, observation features,
   teacher gains, model/DAgger budgets, eval seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-collision-swap.md`](../../tasks/drone-collision-swap.md)
- RFC: [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md)
- Raw results: `results/drone-collision-swap-radius-sweep/` (ignored)
