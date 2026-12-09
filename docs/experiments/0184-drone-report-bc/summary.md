# Experiment 0184 — Learned receiver for the one-shot report

- **Status:** complete (positive but saturated learned-receiver baseline; no
  benchmark freeze)
- **Date:** 2026-12-09
- **Type:** world #2 / learned communication receiver
- **Task:** `world.drone.scout-report.v1` (0183)
- **Code:** `src/fabline/harness/drone_report_bc.py`
- **CLI:** `python -m fabline drone-report-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0075, experiment 0183

## Result in one paragraph

**The blind follower learns to use the one-shot report immediately, so this is a
saturated receiver baseline.** Receiver BC reaches **1.00 success / 10.3699 /
447.5 steps**, matching the scripted teacher **1.00 / 10.3700 / 448.6**; two
DAgger rounds also reach **1.00 / 10.3700 / 449.1**. All six gates pass,
including exact replay and one report per episode. The scout and report channel
remain scripted; this is not learned report generation. No benchmark freeze.

## Method

- Task: 2 drones, one shared target, one report; scout scripted.
- Blind observation: 28 features (own 8 + 16 rays + role/report flags + report
  target offset).
- Action: 2D continuous thrust for the blind follower.
- Model: StandardScaler + MLPRegressor 64×64, random_state 0.
- Training: 100 teacher episodes (45,263 rows); 2 DAgger rounds ×50 student
  episodes (90,363 rows total); 224.4 s.
- Evaluation: seeds 110150–110169, one episode each.
- Baselines: scripted teacher, receiver BC, receiver DAgger.
- Replay: learned receiver actions and report metadata reproduce the joint state
  hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| scripted teacher | 10.3700 | 1.00 | 0.00 | 448.6 | 0.91 | 1.0 |
| receiver BC | 10.3699 | **1.00** | 0.00 | 447.5 | 0.92 | 1.0 |
| receiver DAgger | 10.3700 | **1.00** | 0.00 | 449.1 | 0.91 | 1.0 |

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 BC success | receiver BC ≥0.60 | **pass**, 1.00 |
| H3 DAgger success | receiver DAgger ≥0.80 | **pass**, 1.00 |
| H4 near teacher score | DAgger ≥0.90 × teacher | **pass**, equal |
| H5 replay/hash | exact | **pass** |
| H6 cost | rows/episodes/seconds reported | **pass**, 90,363 rows / 224.4 s |

`positive = true`; no benchmark freeze.

## Interpretation

- **The receiver learns to use the report.** A 64×64 MLP reaches teacher parity
  from demonstrations.
- **The task is saturated for receiver imitation.** BC is already 1.00; DAgger
  adds no gain.
- **The scout and report channel are scripted.** This is not learned report
  generation or emergent language.
- **The report remains one-shot.** No delay, noise, bandwidth, or cost.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. Partial-coordinate report is 0185: target x only; 1.00 vs no-report 0.00.
2. A learned partial receiver or a learned reporter with cost next.
3. Do not tune MLP size, DAgger rounds, seeds, report range, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-scout-report.md`](../../tasks/drone-scout-report.md)
- Raw results: `results/drone-report-bc/` (ignored)
