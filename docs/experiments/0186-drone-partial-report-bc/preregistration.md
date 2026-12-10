# Experiment 0186 — Learned partial-coordinate receiver

- **Status:** preregistered
- **Date:** 2026-12-10
- **Type:** world #2 / learned receiver on a bandwidth-limited report task
- **Task:** `world.drone.partial-report.v1`
- **Code:** `src/fabline/harness/drone_partial_report_bc.py`
- **CLI:** `python -m fabline drone-partial-report-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0076, experiments 0184–0185

## Question

Can a feed-forward receiver learn to use a scalar target-x report plus 16 local
rays and search the missing y coordinate? The scripted teacher solves the task;
this experiment tests whether behaviour cloning learns it, and whether DAgger
recovers the phase-dependent search.

## Pilot (disclosed)

The standard evaluation seeds (110150–110169) and a separate pilot block
(120150–120169) were both used to check feasibility. Results with 20 teacher
episodes, 2 DAgger rounds ×20 episodes, MLP 2×64, 300 iterations:

| Block | BC | DAgger round 0 | DAgger round 1 | Teacher |
|---|---:|---:|---:|---:|
| 110150–110169 | 0.00 | 0.65 | **1.00** (1413.4 steps) | 1.00 |
| 120150–120169 (pilot) | — | 0.80 | **1.00** (1409.8 steps) | 1.00 |

The standard block is a deterministic task audit, not a generalization
estimate. The formal block reuses the standard seeds and the same budget.

## Method

- 2 drones; shared target `(82, 50)`; offset-gap wall; 16 rays each.
- Scout index 0 sees target within 30; blind index 1 receives target **x only**.
- One report per episode, no delay/noise.
- Receiver observation: 27 features (own 8 + 16 rays + role/report flags +
  reported x).
- Teacher: scripted partial report policy (`PartialBlindPolicy`).
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 20 teacher episodes (seeds 31000–31019); DAgger rounds use 20
  episodes each (seeds 32000–32019, 33000–33019) with the current student
  acting in closed loop.
- Evaluation: seeds 110150–110169, one episode each.
- Baselines: scripted teacher, BC, DAgger.
- Replay: actions + report metadata reproduce the joint state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 BC not saturated | BC ≤0.50 |
| H3 DAgger success | DAgger ≥0.80 |
| H4 DAgger gain | DAgger ≥ BC +0.30 |
| H5 near teacher score | DAgger score ≥0.90 × teacher score |
| H6 one report | exactly 1 per episode |
| H7 replay/hash | exact |
| H8 cost | rows and training seconds reported |

## Freeze rule

- All gates pass: valid learned receiver on the partial-coordinate task; no
  automatic benchmark freeze.
- H1 fails: task/teacher regression; stop.
- H2 fails: BC already solves the search; a simpler baseline is enough.
- H3/H4 fail: DAgger does not recover; report the negative result and do not
  tune on test.
- H5 fails: DAgger succeeds but is far from the teacher; report partial.
- H6 fails: report count is not one; fix the channel.
- H7 fails: determinism/replay issue; stop and fix.
- H8 fails: reporting issue.
- Do not tune report range, axis, search gain, target, starts, wall/gap, rays,
  seeds, MLP size, or DAgger budget on test.

## Do not

- Freeze a drone benchmark.
- Claim general bandwidth-limited communication or partial-observability
  results.
- Add a learned reporter, delay, noise, or multi-report behaviour here.
- Mix drone and factory scores.
