# Experiment 0188 — Learned noisy partial-coordinate receiver

- **Status:** preregistered
- **Date:** 2026-12-11
- **Type:** world #2 / learned receiver on a noisy communication task
- **Task:** `world.drone.noisy-partial-report.v1`
- **Code:** `src/fabline/harness/drone_noisy_partial_report_bc.py`
- **CLI:** `python -m fabline drone-noisy-partial-report-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0077, experiments 0186–0187

## Question

Can a feed-forward receiver learn the three-line band search from the 28-feature
noisy observation? The scripted band teacher solves the task; this experiment
tests whether BC learns it and whether DAgger recovers the additional search
phase structure.

## Pilot (disclosed)

With 20 teacher episodes, 3 DAgger rounds ×20, MLP 2×64, 300 iterations, and
pilot seeds 120150–120169:

| Policy | Success | Steps | Final distance |
|---|---:|---:|---:|
| teacher | 1.00 | ~1068 | 0.43 |
| BC | 0.50 | 3626.7 | 8.93 |
| DAgger round 0 | 0.30 | 5145.0 | 18.21 |
| DAgger round 1 | 0.35 | 4336.2 | 17.22 |
| DAgger round 2 | 0.80 | 3520.4 | 3.65 |

The formal block reuses the standard seeds (110150–110169) and the same budget.
This is a deterministic task audit, not a generalization estimate.

## Method

- 2 drones; shared target `(82, 50)`; offset-gap wall; 16 rays each.
- Scout index 0 sees target within 30; blind index 1 receives noisy target x.
- Report noise: `uniform(-1.8, +1.8)` from `default_rng([seed, 7919])`.
- Receiver observation: 28 features (own 8 + 16 rays + role/report flags +
  reported x + noise bound / width).
- Teacher: scripted `NoisyBandBlindPolicy`; three x lines at
  `report_x ± 1.8`, `report_x`.
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 20 teacher episodes (seeds 31000–31019); DAgger rounds use 20
  episodes each (seeds 32000–32019, 33000–33019, 34000–34019).
- Evaluation: seeds 110150–110169, one episode each.
- Baselines: scripted teacher, BC, DAgger.
- Replay: actions + report metadata reproduce the joint state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 BC not saturated | BC ≤0.60 |
| H3 DAgger success | DAgger ≥0.80 |
| H4 DAgger gain | DAgger ≥ BC +0.20 |
| H5 near teacher score | DAgger score ≥0.90 × teacher score |
| H6 one report | exactly 1 per episode |
| H7 replay/hash | exact |
| H8 cost | rows and training seconds reported |

## Freeze rule

- All gates pass: learned noisy receiver matches the scripted band; no
  automatic benchmark freeze.
- H1 fails: task/teacher regression; stop.
- H2 fails: BC already solves the band search; a simpler baseline is enough.
- H3/H4 fail: DAgger does not recover; report the negative result and do not
  tune on test.
- H5 fails: DAgger succeeds but is far from the teacher; report the mixed
  result.
- H6–H8 fail: reporting/determinism issue; fix before interpreting.
- Do not tune noise bound, line spacing, MLP size, DAgger budget, seeds, report
  range, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim general communication-noise or partial-observability results.
- Add a learned reporter, delay, or moving target here.
- Mix drone and factory scores.
